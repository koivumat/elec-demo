"""Tools for step 05 (battery): the one-day optimisation and its economics.

For one planning day with intervals t (length dt hours), buy and sell prices
p_buy[t], p_sell[t] (EUR/MWh), the battery chooses
    c[t]  charging power taken from the grid, kW
    d[t]  discharging power fed into the grid, kW
    s[t]  energy stored at the start of interval t, kWh (s[T]: end of day)
    u[t]  1 if charging is allowed in t, 0 if discharging is (binary)
to maximise the day's money
    sum_t (p_sell[t] d[t] - p_buy[t] c[t]) dt / 1000  -  wear * sum_t d[t] dt
subject to
    s[t+1] = s[t] + eta c[t] dt - d[t] dt / eta      (eta = sqrt(round trip))
    0 <= s[t] <= E,   0 <= c[t] <= P u[t],   0 <= d[t] <= P (1 - u[t])
    s[0] = s[T] = start level (empty or half full)
Without the binary (forbid_simultaneous=no) the model is a plain LP.
Solved with PuLP and the HiGHS solver.
"""

import contextlib
import math
import os
import sys
from dataclasses import dataclass

import numpy as np
import pandas as pd
import pulp

TOL = 1e-6


@dataclass(frozen=True)
class Battery:
    kwh: float  # energy capacity E
    kw: float  # power P, both directions
    roundtrip: float  # share of energy that comes back
    soc_start: str  # "empty" or "half": level at the start and end of every day
    wear: float  # EUR per kWh fed into the grid
    binary: bool  # True: no charging and discharging at once (MILP)

    @property
    def eta(self):
        return math.sqrt(self.roundtrip)

    @property
    def start_kwh(self):
        return 0.0 if self.soc_start == "empty" else self.kwh / 2

    @classmethod
    def from_settings(cls, settings):
        return cls(kwh=float(settings["battery_kwh"]), kw=float(settings["battery_kw"]),
                   roundtrip=float(settings["roundtrip_efficiency"]),
                   soc_start=settings["soc_start"], wear=float(settings["wear_cost"]),
                   binary=settings["forbid_simultaneous"] == "yes")


_quiet_done = False


@contextlib.contextmanager
def quiet_first_solve():
    """HiGHS prints a banner (from C, not Python) on its first use; hide it so
    the terminal output stays short."""
    global _quiet_done
    if _quiet_done:
        yield
        return
    sys.stdout.flush()
    saved, null = os.dup(1), os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 1)
    try:
        yield
    finally:
        os.dup2(saved, 1)
        os.close(null)
        os.close(saved)
        _quiet_done = True


def trade_can_pay(buy, sell, battery):
    """Upper bound: the best sale after losses and wear must beat the cheapest
    purchase. If not, doing nothing is optimal and no solver is needed."""
    best_sell = float(np.max(sell)) - 1000 * battery.wear
    return best_sell * battery.roundtrip > float(np.min(buy))


def idle(n):
    zeros = np.zeros(n)
    return {"profit_eur": 0.0, "charged_kwh": 0.0, "discharged_kwh": 0.0,
            "solved": False, "charge_kw": zeros, "discharge_kw": zeros,
            "soc_kwh": np.zeros(n + 1)}


def solve_day(buy, sell, minutes, battery):
    """Optimal schedule for one day. Returns money and energy, and the
    schedule (kW per interval, kWh at each interval boundary)."""
    buy, sell = np.asarray(buy, float), np.asarray(sell, float)
    dt = np.asarray(minutes, float) / 60
    n = len(buy)
    if not trade_can_pay(buy, sell, battery):
        out = idle(n)
        out["soc_kwh"] = np.full(n + 1, battery.start_kwh)
        return out
    m = pulp.LpProblem("battery_day", pulp.LpMaximize)
    c = [m.add_variable(f"c{t}", lowBound=0, upBound=battery.kw) for t in range(n)]
    d = [m.add_variable(f"d{t}", lowBound=0, upBound=battery.kw) for t in range(n)]
    s = [m.add_variable(f"s{t}", lowBound=0, upBound=battery.kwh) for t in range(n + 1)]
    m += pulp.lpSum((sell[t] * d[t] - buy[t] * c[t]) * dt[t] / 1000
                    - battery.wear * d[t] * dt[t] for t in range(n))
    eta = battery.eta
    for t in range(n):
        m += s[t + 1] == s[t] + eta * c[t] * dt[t] - d[t] * dt[t] / eta
        if battery.binary:
            u = m.add_variable(f"u{t}", cat="Binary")
            m += c[t] <= battery.kw * u
            m += d[t] <= battery.kw * (1 - u)
    m += s[0] == battery.start_kwh
    m += s[n] == battery.start_kwh
    with quiet_first_solve():
        stats = m.solve(pulp.HiGHS(msg=False))
    if stats.status != pulp.LpSolveStatus.Optimal:
        raise RuntimeError(f"Solver status {stats.status} (expected Optimal)")
    charge = np.array([max(v.value(), 0.0) for v in c])
    discharge = np.array([max(v.value(), 0.0) for v in d])
    soc = np.array([v.value() for v in s])
    profit = float(np.sum((sell * discharge - buy * charge) * dt / 1000
                          - battery.wear * discharge * dt))
    return {"profit_eur": profit, "charged_kwh": float(np.sum(charge * dt)),
            "discharged_kwh": float(np.sum(discharge * dt)), "solved": True,
            "charge_kw": charge, "discharge_kw": discharge, "soc_kwh": soc}


def check_schedule(result, minutes, battery):
    """Largest violations of the physics, for the check report (all ~0)."""
    dt = np.asarray(minutes, float) / 60
    c, d, s = result["charge_kw"], result["discharge_kw"], result["soc_kwh"]
    balance = s[1:] - (s[:-1] + battery.eta * c * dt - d * dt / battery.eta)
    return {
        "balance": float(np.max(np.abs(balance))) if len(dt) else 0.0,
        "soc_out_of_range": float(max(0.0, -s.min(), s.max() - battery.kwh)),
        "power_over_limit": float(max(0.0, c.max() - battery.kw, d.max() - battery.kw)),
        "simultaneous": int(np.sum((c > TOL) & (d > TOL))),
    }


def annuity_factor(years, rate):
    """Present value of 1 EUR a year for `years` years at `rate`."""
    if rate == 0:
        return float(years)
    return (1 - (1 + rate) ** -years) / rate


def break_even_price(annual_profit_eur, battery, years, rate):
    """Battery price (EUR per kWh) at which the discounted earnings over its
    life just pay for it."""
    return annual_profit_eur * annuity_factor(years, rate) / battery.kwh


# ------------------------------------------------- many days, per year


def run_days(prices, battery, keep_days=(), log=None, label=""):
    """Optimise every day of a price table (columns day, minutes,
    buy_eur_mwh, sell_eur_mwh). Returns a daily table, the schedules of
    keep_days, and the largest physics violations over all solved days."""
    rows, schedules = [], {}
    worst = {"balance": 0.0, "soc_out_of_range": 0.0, "power_over_limit": 0.0,
             "simultaneous": 0}
    for i, (day, g) in enumerate(prices.groupby("day", sort=True)):
        r = solve_day(g["buy_eur_mwh"].to_numpy(), g["sell_eur_mwh"].to_numpy(),
                      g["minutes"].to_numpy(), battery)
        if r["solved"]:
            for key, value in check_schedule(r, g["minutes"], battery).items():
                worst[key] = max(worst[key], value)
        rows.append({"day": day, "solved": r["solved"],
                     "profit_eur": round(r["profit_eur"], 6),
                     "charged_kwh": round(r["charged_kwh"], 6),
                     "discharged_kwh": round(r["discharged_kwh"], 6),
                     "min_buy": float(g["buy_eur_mwh"].min())})
        if day in keep_days:
            schedules[day] = (g, r)
        if log is not None and (i + 1) % 365 == 0:
            log(f"    {label}: {i + 1} days done")
    daily = pd.DataFrame(rows)
    daily["year"] = daily["day"].map(lambda d: d.year)
    daily["traded"] = daily["discharged_kwh"] > TOL
    return daily, schedules, worst


def yearly_table(daily, battery):
    """Per year: days, days traded, money, energy fed in, full cycles."""
    g = daily.groupby("year")
    out = pd.DataFrame({
        "days": g.size(), "days_traded": g["traded"].sum(),
        "profit_eur": g["profit_eur"].sum(),
        "discharged_kwh": g["discharged_kwh"].sum(),
    })
    out["full_cycles"] = out["discharged_kwh"] / battery.kwh
    out["full_year"] = [days >= (366 if y % 4 == 0 else 365) for y, days in out["days"].items()]
    return out


def headline_mean(year_table, start_year):
    """Mean yearly money over the full years from start_year, and those years."""
    full = year_table[year_table["full_year"] & (year_table.index >= start_year)]
    return float(full["profit_eur"].mean()) if len(full) else float("nan"), list(full.index)


def top_share(daily, share=0.10):
    """Share of all money earned on the best `share` of days."""
    total = daily["profit_eur"].sum()
    if total <= 0:
        return float("nan")
    n = max(1, int(round(share * len(daily))))
    return float(daily["profit_eur"].nlargest(n).sum() / total)
