"""Tools for step 06 (robustness): run the analysis under other choices and
judge which claims survive.

A scenario is a set of changed choices. evaluate() runs steps 02, 04 and 05
for one scenario in memory (no files) with the same functions as those steps,
and returns the headline numbers. Scenarios are independent, so they can run
in parallel; the results do not depend on the order.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

import battery_tools as bt
import choices
import process_tools as pt
import tariff_tools as tt
from common import ROOT

RAW_DIR = ROOT / "data" / "raw"
BATTERY_PRICES = ROOT / "data" / "external" / "battery_prices.csv"

# Choices swept one at a time (each alternative, everything else as now).
SWEPT = ["tariff", "distribution_tariff", "buy_margin", "sell_margin",
         "roundtrip_efficiency", "battery_kwh", "battery_kw", "wear_cost",
         "soc_start", "forbid_simultaneous", "planning_day", "price_resolution",
         "known_anomalies"]
# Choices that only change the money arithmetic: no new optimisation needed.
ECONOMICS = ["lifetime_years", "discount_rate", "headline_from"]
# Modelling details (not facts about the world): should not move the answer.
MODELLING = ["soc_start", "forbid_simultaneous", "planning_day", "price_resolution"]
NOT_SWEPT = {
    "bidding_zone": "swept under tariff=wholesale only (section 'Zones'): the "
                    "household fees are Finnish",
    "sample_start": "the headline uses the full years from headline_from; the "
                    "sample choices only decide which years exist",
    "sample_end": "as sample_start",
    "incomplete_days": "FI has no incomplete day in the sample (step 02), so "
                       "keep and drop give the same data",
}
# Everything a household could plausibly get better or worse at once.
FAVOURABLE = {"distribution_tariff": "caruna_night", "buy_margin": "0",
              "sell_margin": "0", "roundtrip_efficiency": "0.95",
              "battery_kw": "10", "wear_cost": "0"}
UNFAVOURABLE = {"distribution_tariff": "pks_general", "buy_margin": "2.41",
                "sell_margin": "0.60", "roundtrip_efficiency": "0.85",
                "battery_kw": "2.5", "wear_cost": "0.05"}
ZONE_WEAR = ["0", "0.02"]


@dataclass(frozen=True)
class Scenario:
    group: str
    label: str
    changes: tuple  # ((name, value), ...), sorted

    def settings(self, base):
        return choices.resolve({**base, **dict(self.changes)})


def scenario(group, label, changes):
    return Scenario(group, label, tuple(sorted(changes.items())))


def build_scenarios(base):
    """All scenarios that need an optimisation, around the settings `base`."""
    out = [scenario("now", "as chosen now", {})]
    for name in SWEPT:
        c = choices.CHOICES[name]
        for value in (c.default,) + c.alternatives:
            if value != base[name]:
                out.append(scenario("one choice", f"{name} = {value}", {name: value}))
    out.append(scenario("combined", "favourable for the household", FAVOURABLE))
    out.append(scenario("combined", "unfavourable for the household", UNFAVOURABLE))
    zones = choices.CHOICES["bidding_zone"]
    for zone in (zones.default,) + zones.alternatives:
        for wear in ZONE_WEAR:
            out.append(scenario("zone", f"{zone}, wholesale, wear {wear}",
                                {"bidding_zone": zone, "tariff": "wholesale",
                                 "wear_cost": wear}))
    return out


def settings_key(sc, base):
    """Scenarios with the same settings give the same numbers (e.g. the FI
    wholesale zone row and 'tariff = wholesale'): run them once."""
    return tuple(sorted(sc.settings(base).items()))


_processed = {}


def processed(settings):
    """Step 02 output for these settings, computed once per process."""
    keys = ("bidding_zone", "sample_start", "sample_end", "planning_day",
            "known_anomalies", "incomplete_days", "price_resolution")
    key = tuple(settings[k] for k in keys)
    if key not in _processed:
        _processed[key] = pt.process_zone(settings["bidding_zone"], settings, RAW_DIR)["out"]
    return _processed[key]


def summarise(daily, settings):
    """Headline numbers of one run (as in step 05)."""
    battery = bt.Battery.from_settings(settings)
    years, rate = float(settings["lifetime_years"]), float(settings["discount_rate"])
    start = int(settings["headline_from"])
    table = bt.yearly_table(daily, battery)
    mean, head_years = bt.headline_mean(table, start)
    mean22, _ = bt.headline_mean(table, 2022)
    in_head = table.loc[head_years] if head_years else table.iloc[0:0]
    days_head = daily[daily["year"].isin(head_years)]
    return {
        "years": " ".join(map(str, head_years)),
        "eur_per_year": mean,
        "break_even": bt.break_even_price(mean, battery, years, rate),
        "eur_per_year_incl_2022": mean22,
        "break_even_incl_2022": bt.break_even_price(mean22, battery, years, rate),
        "cycles_per_year": float(in_head["full_cycles"].mean()) if len(in_head) else np.nan,
        "days_traded_share": float(days_head["traded"].mean()) if len(days_head) else np.nan,
        "top10_share": bt.top_share(days_head) if len(days_head) else np.nan,
    }


def evaluate(settings):
    """Run one set of settings (steps 02, 04, 05 in memory): headline numbers
    and the daily table."""
    prices = tt.household_prices(processed(settings), settings)
    daily, _, _ = bt.run_days(prices, bt.Battery.from_settings(settings))
    return summarise(daily, settings), daily


def row(sc, numbers):
    return {"group": sc.group, "label": sc.label,
            "changes": ", ".join(f"{k}={v}" for k, v in sc.changes) or "-", **numbers}


def economics_rows(daily_now, base):
    """Scenarios that only change the arithmetic, from the current run."""
    rows = []
    for name in ECONOMICS:
        c = choices.CHOICES[name]
        for value in (c.default,) + c.alternatives:
            if value != base[name]:
                s = choices.resolve({**base, name: value})
                rows.append(row(scenario("economics", f"{name} = {value}", {name: value}),
                                summarise(daily_now, s)))
    return rows


def battery_prices():
    return pd.read_csv(BATTERY_PRICES)


# --------------------------------------------------------------- claims


def _fmt(x, digits=0):
    return "-" if pd.isna(x) else f"{x:,.{digits}f}".replace(",", " ")


def margin_verdict(value, limit):
    """'supported' when value < limit, 'supported, narrowly' within 25 %."""
    if value >= limit:
        return "not supported"
    return "supported" if limit / value >= 1.25 else "supported, narrowly"


def claims(results, base, prices, anomaly=None):
    """The claims, each with a verdict computed from the results.

    Returns rows (claim, verdict, evidence). A verdict is 'supported',
    'supported, narrowly', 'not supported' or 'partly'; the evidence says
    why, with numbers. anomaly: optional dict (day, eur, year_eur) with what
    the current run earned on the known anomaly day and in its year.
    """
    low, high = prices["eur_per_kwh"].min(), prices["eur_per_kwh"].max()
    cheapest = prices.loc[prices["eur_per_kwh"].idxmin(), "label"]
    now = results[results["group"] == "now"].iloc[0]
    rows = []

    house = results[(results["group"].isin(["now", "one choice", "combined"]))
                    & ~results["changes"].str.contains("tariff=household_no_tax|tariff=wholesale")]
    if base["tariff"] == "household" and base["bidding_zone"] == "FI" and len(house):
        worst = house[["break_even", "break_even_incl_2022"]].max(axis=1)
        top = house.loc[worst.idxmax()]
        best = float(worst.max())
        ok = best < low
        rows.append([
            "Under Finnish household prices, pure grid arbitrage does not pay for "
            "a home battery.",
            margin_verdict(best, low),
            f"In all {len(house)} household scenarios, including 2022 or not, the "
            f"break-even battery price is at most {_fmt(best)} EUR/kWh "
            f"('{top['label']}'), against {_fmt(low)} EUR/kWh for the cheapest "
            f"installed battery found ({cheapest}): "
            + (f"a factor of {low / best:.1f} too low." if ok else "the gap closes."),
        ])

    zone = results[results["group"] == "zone"]
    fi = zone[zone["label"].str.startswith(f"{base['bidding_zone']}, ")]
    if len(fi):
        best = float(fi[["break_even", "break_even_incl_2022"]].max(axis=1).max())
        rows.append([
            f"Even without fees and taxes (wholesale prices), arbitrage alone would "
            f"not pay for a home battery in {base['bidding_zone']}.",
            margin_verdict(best, low),
            f"Wholesale break-even at most {_fmt(best)} EUR/kWh (wear 0, 2022 "
            f"included or not), against {_fmt(low)}-{_fmt(high)} EUR/kWh for the "
            f"installed home batteries found ({100 * (1 - best / low):.0f} % below the "
            "cheapest). Note: grid-scale batteries cost less per kWh than home ones; "
            "we have no source for their price here.",
        ])
        above = zone[zone["break_even"] >= low]
        rows.append([
            "With wholesale prices (no fees), the price swings in some neighbouring "
            "zones would be large enough to pay for a battery at home-battery prices.",
            "supported" if len(above) else "not supported",
            ("Break-even at or above the cheapest installed price in: "
             + "; ".join(f"{r['label']} ({_fmt(r['break_even'])})" for _, r in above.iterrows())
             + ". A hypothetical: a household there pays its own fees and taxes, which "
             "this run leaves out. It shows that large enough price swings exist."
             if len(above) else
             "No zone reaches the cheapest installed price with the headline years: "
             + "; ".join(f"{r['label']}: {_fmt(r['break_even'])}"
                         for _, r in zone.iterrows() if r["label"].endswith("wear 0"))
             + " EUR/kWh."),
        ])

    whole = results[results["changes"] == "tariff=wholesale"]
    if base["tariff"] == "household" and len(whole):
        share = now["eur_per_year"] / whole.iloc[0]["eur_per_year"]
        rows.append([
            "The household fees and taxes, not a lack of price swings, are the "
            "main reason household arbitrage earns so little.",
            "supported" if share < 0.5 else "partly",
            f"The same battery earns {_fmt(now['eur_per_year'])} EUR a year with "
            f"household prices and {_fmt(whole.iloc[0]['eur_per_year'])} EUR with "
            f"wholesale prices: the fees and taxes take {100 * (1 - share):.0f} % of "
            "the earnings. But the wholesale earnings are not enough either "
            "(claim above), so the fees are the main reason, not the only one.",
        ])

    model = results[results["changes"].str.split("=").str[0].isin(MODELLING)
                    & (results["group"] == "one choice")]
    if len(model):
        rel_change = (model["break_even"] / now["break_even"] - 1).abs()
        worst = model.loc[rel_change.idxmax()]
        ok = rel_change.max() < 0.25
        rows.append([
            "The answer does not hinge on modelling details (start level, LP or "
            "MILP, planning day, time resolution).",
            "supported" if ok else "partly",
            f"Changing one of them moves the break-even price by at most "
            f"{100 * rel_change.max():.0f} % ('{worst['label']}': "
            f"{_fmt(worst['break_even'])} against {_fmt(now['break_even'])} EUR/kWh).",
        ])

    one = results[results["group"] == "one choice"].copy()
    if len(one):
        one["choice"] = one["changes"].str.split("=").str[0]
        one["move"] = (one["break_even"] - now["break_even"]).abs()
        rank = one.groupby("choice")["move"].max().sort_values(ascending=False)
        rows.append([
            "Which assumptions matter most for the answer.",
            "(ranking)",
            "Largest change in the break-even price when one choice changes: "
            + "; ".join(f"{name} {_fmt(move)} EUR/kWh" for name, move in rank.head(5).items())
            + ".",
        ])

    if not pd.isna(now["top10_share"]):
        extra = ""
        if anomaly and anomaly["year_eur"] > 0:
            extra = (f" On {anomaly['day']} alone (prices down to -500 EUR/MWh) the "
                     f"battery earned {_fmt(anomaly['eur'], 2)} EUR, "
                     f"{100 * anomaly['eur'] / anomaly['year_eur']:.0f} % of that year's "
                     "earnings.")
        rows.append([
            "The earnings depend on a few days with extreme prices.",
            "supported" if now["top10_share"] > 0.5 else "not supported",
            f"{100 * now['top10_share']:.0f} % of the earnings come from the best 10 % "
            f"of days; the battery trades on {100 * now['days_traded_share']:.0f} % of "
            f"days.{extra} Such days are rare and hard to predict, so past earnings "
            "say little about future ones.",
        ])

    if not pd.isna(now["eur_per_year_incl_2022"]) and now["eur_per_year"] > 0:
        ratio = now["eur_per_year_incl_2022"] / now["eur_per_year"]
        rows.append([
            "2022 was exceptional; an average that includes it overstates what a "
            "battery earns in a normal year.",
            "supported" if ratio > 1.3 else "not supported",
            f"With 2022 the mean is {_fmt(now['eur_per_year_incl_2022'])} EUR a year, "
            f"without it {_fmt(now['eur_per_year'])} EUR ({ratio:.1f} times as much).",
        ])
    return rows
