"""Step 05: what the battery earns, day by day, and what it may cost.

Reads data/processed/tariff_prices.parquet (step 04) and
data/processed/prices.parquet (step 02), and the battery and economics
choices. Optimises every planning day (battery_tools.solve_day), for the
chosen tariff and, for comparison, the other two tariffs. Writes:
- checks/05_battery.md
- results/05_daily.csv         one row per day (chosen tariff)
- results/05_yearly.csv        per year and tariff
- results/05_headline.csv      mean yearly profit and break-even battery price
- figures/05_example_days.svg, 05_yearly_profit.svg, 05_profit_concentration.svg
(non-default runs: the same under variants/<name>/).

Run:  python run_all.py --steps 05     (needs steps 02 and 04 first)
"""

import matplotlib

matplotlib.use("Agg")  # draw to files only, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import battery_tools as bt  # noqa: E402
import describe_tools as dt  # noqa: E402
import tariff_tools as tt  # noqa: E402
from common import Report, output_dir, rel, run, say, start_step  # noqa: E402

STEP = "05_battery"
TARIFFS = ["household", "household_no_tax", "wholesale"]
TARIFF_COLORS = {"household": "#257de0", "household_no_tax": "#f47230",
                 "wholesale": "#00b894"}
TEXT, GRID = "#333333", "#e6e6e6"


def fmt(x, digits=2):
    return "-" if pd.isna(x) else f"{x:,.{digits}f}".replace(",", " ")


# ------------------------------------------------------------- optimise


def run_days(prices, battery, label, keep_days=()):
    """Optimise every day. Returns a daily table and the schedules of
    keep_days, and the largest physics violations over all solved days."""
    rows, schedules = [], {}
    worst = {"balance": 0.0, "soc_out_of_range": 0.0, "power_over_limit": 0.0,
             "simultaneous": 0}
    for i, (day, g) in enumerate(prices.groupby("day", sort=True)):
        r = bt.solve_day(g["buy_eur_mwh"].to_numpy(), g["sell_eur_mwh"].to_numpy(),
                         g["minutes"].to_numpy(), battery)
        if r["solved"]:
            for key, value in bt.check_schedule(r, g["minutes"], battery).items():
                worst[key] = max(worst[key], value)
        rows.append({"day": day, "solved": r["solved"],
                     "profit_eur": round(r["profit_eur"], 6),
                     "charged_kwh": round(r["charged_kwh"], 6),
                     "discharged_kwh": round(r["discharged_kwh"], 6),
                     "min_buy": float(g["buy_eur_mwh"].min())})
        if day in keep_days:
            schedules[day] = (g, r)
        if (i + 1) % 365 == 0:
            say(f"    {label}: {i + 1} days done")
    daily = pd.DataFrame(rows)
    daily["year"] = daily["day"].map(lambda d: d.year)
    daily["traded"] = daily["discharged_kwh"] > bt.TOL
    return daily, schedules, worst


def yearly(daily, battery):
    g = daily.groupby("year")
    out = pd.DataFrame({
        "days": g.size(), "days_traded": g["traded"].sum(),
        "profit_eur": g["profit_eur"].sum(),
        "discharged_kwh": g["discharged_kwh"].sum(),
    })
    out["full_cycles"] = out["discharged_kwh"] / battery.kwh
    out["full_year"] = [days >= (366 if y % 4 == 0 else 365) for y, days in out["days"].items()]
    return out


def headline(year_table, start_year):
    full = year_table[year_table["full_year"] & (year_table.index >= start_year)]
    return float(full["profit_eur"].mean()) if len(full) else float("nan"), list(full.index)


def top_share(daily, share=0.10):
    """Share of all profit earned on the best `share` of days."""
    total = daily["profit_eur"].sum()
    if total <= 0:
        return float("nan")
    n = max(1, int(round(share * len(daily))))
    return float(daily["profit_eur"].nlargest(n).sum() / total)


# ------------------------------------------------------------- figures


def style(ax):
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8)


def save(fig, path):
    fig.tight_layout()
    fig.savefig(path, format="svg", metadata={"Date": None})
    plt.close(fig)


def figure_example_days(examples, battery, path):
    fig, axes = plt.subplots(2, len(examples), figsize=(9, 4.8), sharex=True,
                             squeeze=False)
    for col, (title, (g, r)) in enumerate(examples):
        local = pd.DatetimeIndex(g["time_utc"]).tz_convert(tt.HELSINKI)
        x = np.asarray(local.hour + local.minute / 60, float)
        edges = np.append(x, x[-1] + g["minutes"].iloc[-1] / 60)
        top, bottom = axes[0][col], axes[1][col]
        top.stairs(g["buy_eur_mwh"].to_numpy(), edges, baseline=None,
                   color="#f47230", linewidth=1.6, label="buy")
        top.stairs(g["sell_eur_mwh"].to_numpy(), edges, baseline=None,
                   color="#00b894", linewidth=1.6, label="sell")
        top.set_title(title, loc="left", fontsize=9)
        bottom.plot(edges, r["soc_kwh"], color="#257de0", linewidth=1.8)
        bottom.fill_between(edges, 0, r["soc_kwh"], color="#257de0", alpha=0.15,
                            linewidth=0)
        bottom.set_ylim(0, battery.kwh * 1.05)
        bottom.set_xticks(range(0, 25, 6))
        bottom.set_xlabel("hour of day, Helsinki time", fontsize=8)
        for ax in (top, bottom):
            style(ax)
    axes[0][0].set_ylabel("EUR/MWh", fontsize=8)
    axes[1][0].set_ylabel("stored energy, kWh", fontsize=8)
    axes[0][0].legend(frameon=False, fontsize=8, ncols=2, loc="lower left",
                      bbox_to_anchor=(0, 1.12))
    save(fig, path)


def figure_yearly_profit(tables, path):
    years = sorted(set().union(*[t.index for t in tables.values()]))
    x = np.arange(len(years))
    width = 0.8 / len(tables)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    for i, (tariff, t) in enumerate(tables.items()):
        values = t["profit_eur"].reindex(years).to_numpy()
        ax.bar(x - 0.4 + width * (i + 0.5), values, width=width * 0.9,
               color=TARIFF_COLORS[tariff], label=tariff)
    ax.set_xticks(x, [str(y) + ("" if all(t.loc[y, "full_year"] for t in tables.values()
                                          if y in t.index) else "*") for y in years])
    ax.set_title("Battery earnings per year, EUR (* part of a year)", loc="left",
                 fontsize=10)
    style(ax)
    ax.legend(frameon=False, fontsize=8, ncols=3, loc="lower left", bbox_to_anchor=(0, 1.1))
    save(fig, path)


def figure_concentration(dailies, path):
    fig, ax = plt.subplots(figsize=(8, 3.6))
    for tariff, daily in dailies.items():
        p = np.sort(daily["profit_eur"].to_numpy())[::-1]
        if p.sum() <= 0:
            continue
        share_days = np.arange(1, len(p) + 1) / len(p) * 100
        ax.plot(share_days, np.cumsum(p) / p.sum() * 100, color=TARIFF_COLORS[tariff],
                linewidth=1.8, label=tariff)
    ax.plot([0, 100], [0, 100], color="#999999", linewidth=0.8, linestyle="--")
    ax.text(62, 52, "every day earns the same", fontsize=8, color=TEXT, rotation=0)
    ax.set_xlabel("share of days, best first (%)", fontsize=9)
    ax.set_ylabel("share of all earnings (%)", fontsize=9)
    ax.set_title("How much of the earnings come from the best days", loc="left",
                 fontsize=10)
    style(ax)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    save(fig, path)


# ----------------------------------------------------------------- main


def main():
    settings, variant = start_step(__doc__)
    folder = output_dir("data/processed", variant)
    src = folder / "tariff_prices.parquet"
    if not src.exists():
        say(f"ERROR: {rel(src)} not found. Run steps 02 and 04 first: "
            "python run_all.py --steps 02-05")
        raise SystemExit(2)
    chosen = settings["tariff"]
    battery = bt.Battery.from_settings(settings)
    years_life, rate = float(settings["lifetime_years"]), float(settings["discount_rate"])
    start_year = int(settings["headline_from"])

    # Prices for every tariff: the chosen one from step 04, the others made
    # here the same way, for comparison only.
    spot = pd.read_parquet(folder / "prices.parquet")
    prices = {chosen: pd.read_parquet(src)}
    for tariff in TARIFFS:
        if tariff not in prices:
            p = tt.household_prices(spot, {**settings, "tariff": tariff})
            prices[tariff] = p[["time_utc", "day", "minutes", "buy_eur_mwh", "sell_eur_mwh"]]

    # Example days: the typical day of step 04 (median 2-hour spread of the
    # latest full year) and the chosen tariff's best day.
    say(f"Optimising {prices[chosen]['day'].nunique()} days per tariff ...")
    typical_day, _ = dt.typical_day(spot)
    dailies, worsts = {}, {}
    for tariff in TARIFFS:
        dailies[tariff], kept, worsts[tariff] = run_days(
            prices[tariff], battery, tariff, keep_days=(typical_day,) if tariff == chosen else ())
        if tariff == chosen:
            schedules = kept
    best_day = dailies[chosen].loc[dailies[chosen]["profit_eur"].idxmax(), "day"]
    g = prices[chosen][prices[chosen]["day"] == best_day]
    schedules[best_day] = (g, bt.solve_day(g["buy_eur_mwh"], g["sell_eur_mwh"],
                                           g["minutes"], battery))

    tables = {t: yearly(dailies[t], battery) for t in TARIFFS}

    # LP versus MILP, on the days where it can matter (a negative buy price)
    other = bt.Battery(**{**battery.__dict__, "binary": not battery.binary})
    lp_rows = []
    for tariff in TARIFFS:
        neg_days = set(dailies[tariff].loc[dailies[tariff]["min_buy"] < 0, "day"])
        p = prices[tariff][prices[tariff]["day"].isin(neg_days)]
        alt, _, _ = run_days(p, other, tariff + " (other model)") if len(p) else (
            pd.DataFrame(columns=["profit_eur"]), None, None)
        here = dailies[tariff][dailies[tariff]["day"].isin(neg_days)]["profit_eur"].sum()
        lp_rows.append([tariff, len(neg_days), fmt(here), fmt(alt["profit_eur"].sum())])

    # ------------------------------------------------------------ outputs
    results = output_dir("results", variant)
    out_daily = dailies[chosen].drop(columns=["year"])
    out_daily.to_csv(results / "05_daily.csv", index=False, lineterminator="\n",
                     float_format="%.6f")
    pd.concat({t: tab for t, tab in tables.items()}, names=["tariff", "year"]).round(4).to_csv(
        results / "05_yearly.csv", lineterminator="\n")
    head_rows = []
    for t in TARIFFS:
        for start in sorted({start_year, 2022}):
            mean, years = headline(tables[t], start)
            head_rows.append({"tariff": t, "from": start, "years": " ".join(map(str, years)),
                              "mean_profit_eur": round(mean, 4),
                              "break_even_eur_per_kwh": round(
                                  bt.break_even_price(mean, battery, years_life, rate), 4)})
    heads = pd.DataFrame(head_rows)
    heads.to_csv(results / "05_headline.csv", index=False, lineterminator="\n")

    plt.rcParams["svg.hashsalt"] = "elec-demo"
    figs = output_dir("figures", variant)
    examples = [(f"Typical day {typical_day} ({chosen})", schedules[typical_day]),
                (f"Best day {best_day} ({chosen})", schedules[best_day])]
    figure_example_days(examples, battery, figs / "05_example_days.svg")
    figure_yearly_profit(tables, figs / "05_yearly_profit.svg")
    figure_concentration({t: d[d["year"] >= start_year] for t, d in dailies.items()},
                         figs / "05_profit_concentration.svg")

    # ------------------------------------------------------------- report
    rep = Report(STEP, "Battery earnings")
    zone = settings["bidding_zone"]
    rep.text(f"Zone **{zone}**, tariff **{chosen}**. A {battery.kwh:g} kWh battery with "
             f"{battery.kw:g} kW, round trip {battery.roundtrip:.0%}, "
             f"{battery.soc_start} at the start and end of every planning day, "
             f"wear cost {battery.wear:g} EUR/kWh, "
             f"{'MILP (no charging and discharging at once)' if battery.binary else 'plain LP'}. "
             "Every day is planned with that day's prices, which are known the day before.")
    rep.text("The model (see `code/battery_tools.py`): maximise sum(sell x discharge - "
             "buy x charge) over the day, with the stored energy following charging "
             "and discharging (with losses), within the battery's size and power. "
             "Days where no trade can pay (best sale after losses below the cheapest "
             "purchase) are not sent to the solver: doing nothing is optimal there.")

    rep.heading("The answer")
    rows = []
    for t in TARIFFS:
        h = heads[heads["tariff"] == t].set_index("from")
        rows.append([t, h.loc[start_year, "years"], fmt(h.loc[start_year, "mean_profit_eur"]),
                     fmt(h.loc[start_year, "break_even_eur_per_kwh"], 0),
                     fmt(h.loc[2022, "mean_profit_eur"]) if 2022 in h.index else "-",
                     fmt(h.loc[2022, "break_even_eur_per_kwh"], 0) if 2022 in h.index else "-"])
    rep.table(["tariff", "full years", "EUR a year", "break-even EUR/kWh",
               "EUR a year incl. 2022", "break-even incl. 2022"], rows)
    rep.text(f"Break-even battery price: the price per kWh of storage at which the "
             f"yearly earnings, over {years_life:g} years and discounted at "
             f"{rate:.0%}, just pay for the battery (annuity factor "
             f"{bt.annuity_factor(years_life, rate):.2f}). A battery costing more per "
             "kWh does not pay off from arbitrage alone. Compare it with what home "
             "batteries cost installed.")
    rep.text("EXPECT: household earnings a small fraction of wholesale ones (step 04: "
             "buying costs about 90 EUR/MWh more than selling pays); without the "
             "electricity tax a little more; wholesale earnings below step 03's "
             "upper bound unless the battery often cycles more than once a day.")
    rep.text(f"Note on wear: with wear cost {battery.wear:g} EUR/kWh, cycling costs "
             "nothing in the model, so the battery cycles whenever the price gap "
             "beats the losses, under wholesale prices often twice a day or more "
             "(see 'full cycles' below). Real batteries wear with every cycle; "
             "wear_cost=0.02 or 0.05 shows how much that changes the answer.")

    rep.heading("Per year")
    for t in TARIFFS:
        tab = tables[t]
        rep.text(f"**{t}**" + (" (the chosen tariff)" if t == chosen else ""))
        rep.table(["year", "days", "days traded", "EUR", "MWh fed into the grid",
                   "full cycles"],
                  [[f"{y}{'' if r.full_year else '*'}", int(r.days), int(r.days_traded),
                    fmt(r.profit_eur), fmt(r.discharged_kwh / 1000, 3), fmt(r.full_cycles, 1)]
                   for y, r in tab.iterrows()])
    rep.text("\\* part of a year. Full cycles: energy fed into the grid divided by "
             "the battery size.")
    ub = output_dir("results", variant) / "03_upper_bound.csv"
    if ub.exists() and battery.kw * 2 == battery.kwh:
        bound = pd.read_csv(ub, index_col=0)
        rep.text("Step 03's upper bound for a 2-hour battery of this size (one cycle a "
                 "day, no losses, spot prices): "
                 + "; ".join(f"{y}: {fmt(bound.loc[y, 'eur_per_kwh_2h'] * battery.kwh)} EUR"
                             for y in bound.index) + ". Compare with the wholesale row.")
    rep.text("![05_yearly_profit.svg](../figures/05_yearly_profit.svg)")

    rep.heading("A few days earn most of it")
    rep.table(["tariff", f"days from {start_year}", "days traded",
               "share of earnings from the best 10 % of days"],
              [[t, int((d["year"] >= start_year).sum()),
                int(d.loc[d["year"] >= start_year, "traded"].sum()),
                "-" if np.isnan(s := top_share(d[d["year"] >= start_year]))
                else f"{100 * s:.0f} %"] for t, d in dailies.items()])
    rep.text("![05_profit_concentration.svg](../figures/05_profit_concentration.svg)")
    rep.text("EXPECT: with household prices, most days earn nothing and a handful of "
             "price-spike days earn almost everything; wholesale earnings are spread "
             "more evenly.")

    rep.heading("Two example days")
    for title, (g, r) in examples:
        rep.text(f"{title}: earned {fmt(r['profit_eur'], 4)} EUR, took "
                 f"{fmt(r['charged_kwh'], 2)} kWh from the grid, fed in "
                 f"{fmt(r['discharged_kwh'], 2)} kWh.")
    rep.text("![05_example_days.svg](../figures/05_example_days.svg)")
    rep.text("EXPECT: on the typical day the battery stays empty (no trade pays); on "
             "the best day it charges when buying is cheapest and empties into the "
             "highest selling prices.")

    rep.heading("Checks a machine can do, shown for a person")
    rows = []
    for t in TARIFFS:
        d, w = dailies[t], worsts[t]
        rows.append([t, int(d["solved"].sum()), fmt(d["profit_eur"].min(), 6),
                     f"{w['balance']:.1e}", f"{w['soc_out_of_range']:.1e}",
                     f"{w['power_over_limit']:.1e}", w["simultaneous"]])
    rep.table(["tariff", "days solved", "lowest day's profit", "energy balance error",
               "stored energy outside 0..E", "power over limit",
               "intervals charging and discharging at once"], rows)
    rep.text("EXPECT: lowest day's profit 0 or more (doing nothing is always allowed); "
             "errors about 1e-9 or smaller; no interval charging and discharging at once "
             "when forbid_simultaneous=yes.")
    rep.text("**MILP or LP?** On days with a negative buy price, the other model "
             f"({'LP' if battery.binary else 'MILP'}) for comparison:")
    rep.table(["tariff", "days with a negative buy price",
               f"earnings ({'MILP' if battery.binary else 'LP'}, used)",
               f"earnings ({'LP' if battery.binary else 'MILP'})"], lp_rows)
    rep.text("EXPECT: the LP earns more on those days by charging and discharging at "
             "once, burning energy that it is paid to take; with household prices a "
             "negative buy price is rare (fees and tax come on top of spot).")

    rep.heading("Outputs")
    rep.bullets([f"`{rel(results / '05_daily.csv')}`: one row per day ({chosen})",
                 f"`{rel(results / '05_yearly.csv')}`: per year and tariff",
                 f"`{rel(results / '05_headline.csv')}`: the answer table above"])
    rep.choices_in_effect(settings)
    rep.heading("What a person should check")
    rep.bullets([
        "The answer: the order of magnitude; household against wholesale.",
        "Per year: the days add up; full cycles are plausible (at most a few hundred a year).",
        "The example days: the battery does what EXPECT says.",
        "The machine checks: all as EXPECT says.",
    ])
    report = rep.write(variant)
    h = heads[(heads["tariff"] == chosen) & (heads["from"] == start_year)].iloc[0]
    say(f"{chosen}: {fmt(h['mean_profit_eur'])} EUR a year, break-even "
        f"{fmt(h['break_even_eur_per_kwh'], 0)} EUR/kWh")
    say(f"Report written: {rel(report)}")


if __name__ == "__main__":
    run(main)
