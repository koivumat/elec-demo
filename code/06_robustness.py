"""Step 06: is the answer robust? Rerun steps 02-05 under other choices.

Around the current settings, changes each choice to each of its
alternatives (one at a time), adds a most and a least favourable household
case and a wholesale run for every zone, and judges which claims survive.
Runs in memory, in parallel; takes several minutes. Writes:
- checks/06_robustness.md         the report, with the claims and their verdicts
- results/06_scenarios.csv        one row per scenario
- figures/06_break_even.svg       break-even battery price per scenario
- figures/06_zones.svg            wholesale break-even per zone
(non-default runs: the same under variants/<name>/).

Run:  python run_all.py --steps 06     (needs the raw data of step 01)
"""

import os
from concurrent.futures import ProcessPoolExecutor

import matplotlib

matplotlib.use("Agg")  # draw to files only, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import process_tools as pt  # noqa: E402
import robustness_tools as rt  # noqa: E402
from common import Report, ZONE_COLORS, output_dir, rel, run, say, start_step  # noqa: E402

STEP = "06_robustness"
BLUE, TEXT, GRID, BAND = "#257de0", "#333333", "#e6e6e6", "#f2a600"


def fmt(x, digits=0):
    return "-" if pd.isna(x) else f"{x:,.{digits}f}".replace(",", " ")


def pct(x):
    return "-" if pd.isna(x) else f"{100 * x:.0f} %"


# ------------------------------------------------------------- figures


def style(ax):
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8)


def price_band(ax, prices, vertical=True):
    low, high = prices["eur_per_kwh"].min(), prices["eur_per_kwh"].max()
    if vertical:
        ax.axvspan(low, high, color=BAND, alpha=0.25, linewidth=0)
    else:
        ax.axhspan(low, high, color=BAND, alpha=0.25, linewidth=0)
    return low, high


def figure_break_even(table, now, prices, path):
    t = table.sort_values("break_even", kind="stable").copy()
    now_years = table.loc[table["group"] == "now", "years"].iloc[0]
    other = t["years"] != now_years  # averaged over other years: not comparable
    t.loc[other, "label"] = t.loc[other, "label"] + " (years " + t.loc[other, "years"] + ")"
    fig, ax = plt.subplots(figsize=(8, 0.22 * len(t) + 1.4))
    y = np.arange(len(t))
    low, high = price_band(ax, prices)
    ax.hlines(y, 0, t["break_even"], color=GRID, linewidth=1)
    ax.plot(t["break_even"], y, "o", color=BLUE, markersize=5)
    ax.axvline(now, color="#999999", linewidth=1, linestyle="--")
    ax.set_yticks(y, t["label"], fontsize=7)
    ax.set_xlim(0, max(high, t["break_even"].max()) * 1.08)
    ax.text(low, len(t) - 0.2, " installed home batteries", fontsize=7, color=TEXT, va="bottom")
    ax.text(now, -1.2, " as chosen now", fontsize=7, color=TEXT, va="top")
    ax.set_xlabel("break-even battery price, EUR per kWh (headline years)", fontsize=8)
    ax.set_title("What a battery may cost to pay off, per scenario", loc="left", fontsize=10)
    ax.set_ylim(-1.6, len(t) + 0.6)
    style(ax)
    fig.tight_layout()
    fig.savefig(path, format="svg", metadata={"Date": None})
    plt.close(fig)


def figure_zones(zone_rows, prices, path):
    zones = list(dict.fromkeys(r.split(",")[0] for r in zone_rows["label"]))
    x = np.arange(len(zones))
    fig, ax = plt.subplots(figsize=(8, 3.6))
    low, high = price_band(ax, prices, vertical=False)
    shades = {"0": 1.0, "0.02": 0.45}
    for i, wear in enumerate(rt.ZONE_WEAR):
        values = [zone_rows.loc[zone_rows["label"] == f"{z}, wholesale, wear {wear}",
                                "break_even"].iloc[0] for z in zones]
        bars = ax.bar(x - 0.2 + 0.4 * i, values, width=0.36,
                      color=[ZONE_COLORS[z] for z in zones], alpha=shades[wear],
                      label=f"wear cost {wear} EUR/kWh")
        for b, v in zip(bars, values):
            ax.text(b.get_x() + b.get_width() / 2, v, fmt(v), ha="center", va="bottom",
                    fontsize=7, color=TEXT)
    ax.set_xticks(x, zones)
    ax.text(len(zones) - 0.5, high, "installed home batteries ", fontsize=7, color=TEXT,
            ha="right", va="bottom")
    ax.set_ylabel("break-even, EUR per kWh", fontsize=8)
    ax.set_title("Wholesale arbitrage by zone (left bar: no wear cost; right: 0.02 EUR/kWh)",
                 loc="left", fontsize=10)
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8)
    fig.tight_layout()
    fig.savefig(path, format="svg", metadata={"Date": None})
    plt.close(fig)


# -------------------------------------------------------------------- main


def main():
    settings, variant = start_step(__doc__)
    base = dict(settings)
    scenarios = rt.build_scenarios(base)
    keys = list(dict.fromkeys(rt.settings_key(s, base) for s in scenarios))
    workers = max(1, min(os.cpu_count() or 1, len(keys)))
    say(f"{len(scenarios)} scenarios ({len(keys)} different runs) on {workers} "
        "processes; this takes several minutes ...")
    numbers, daily_now = {}, None
    now_key = rt.settings_key(scenarios[0], base)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, (key, (nums, daily)) in enumerate(
                zip(keys, pool.map(rt.evaluate, [dict(k) for k in keys]))):
            numbers[key] = nums
            if key == now_key:
                daily_now = daily
            if (i + 1) % 5 == 0 or i + 1 == len(keys):
                say(f"    {i + 1} of {len(keys)} runs done")
    rows = [rt.row(s, numbers[rt.settings_key(s, base)]) for s in scenarios]
    rows += rt.economics_rows(daily_now, base)
    table = pd.DataFrame(rows)

    results = output_dir("results", variant)
    table.round(4).to_csv(results / "06_scenarios.csv", index=False, lineterminator="\n")
    prices = rt.battery_prices()
    now = table[table["group"] == "now"].iloc[0]

    plt.rcParams["svg.hashsalt"] = "elec-demo"
    figs = output_dir("figures", variant)
    figure_break_even(table[table["group"] != "zone"], now["break_even"], prices,
                      figs / "06_break_even.svg")
    figure_zones(table[table["group"] == "zone"], prices, figs / "06_zones.svg")

    # ------------------------------------------------------------- report
    rep = Report(STEP, "Robustness and what the results mean")
    rep.text(
        f"Steps 02-05 rerun (in memory) for {len(scenarios) + len(rt.ECONOMICS) * 2 - 1} "
        "scenarios around the current choices: each choice changed to each of its "
        "alternatives, one at a time; a most and a least favourable household case; "
        "and wholesale arbitrage in every zone. Headline years: the full years from "
        f"headline_from ({now['years']}). Break-even battery price: what a battery may "
        "cost per kWh for its discounted earnings to pay for it (step 05).")

    rep.heading("The answer under every scenario")
    order = {"now": 0, "one choice": 1, "economics": 2, "combined": 3, "zone": 4}
    shown = table.assign(o=table["group"].map(order)).sort_values(["o"], kind="stable")
    rep.table(["group", "scenario", "headline years", "EUR a year", "break-even EUR/kWh",
               "EUR a year incl. 2022", "break-even incl. 2022", "full cycles a year",
               "days traded", "earnings from best 10 % of days"],
              [[r["group"], r["label"], r["years"], fmt(r["eur_per_year"]), fmt(r["break_even"]),
                fmt(r["eur_per_year_incl_2022"]), fmt(r["break_even_incl_2022"]),
                fmt(r["cycles_per_year"]), pct(r["days_traded_share"]),
                pct(r["top10_share"])] for _, r in shown.iterrows()])
    rep.text("Favourable for the household: " + ", ".join(f"{k}={v}" for k, v in rt.FAVOURABLE.items())
             + ". Unfavourable: " + ", ".join(f"{k}={v}" for k, v in rt.UNFAVOURABLE.items())
             + f". The same table: `{rel(results / '06_scenarios.csv')}`.")
    rep.text("Read the headline years: with known_anomalies=drop, 2023 is no longer a "
             "full year and drops out of the headline average, so that row is not "
             "comparable with the others (the claims below measure that day directly). "
             "'Days traded' and 'best 10 %' count the headline years only (step 05 "
             "counts every day from headline_from, so its share differs slightly).")
    rep.text("![06_break_even.svg](../figures/06_break_even.svg)")
    rep.text("Each dot: one scenario (not the zone runs). Dashed line: as chosen now. "
             "Shaded: installed home battery prices found (below).")
    rep.heading("Zones, with wholesale prices")
    rep.text("![06_zones.svg](../figures/06_zones.svg)")
    rep.text("Household fees are Finnish, so the zones are compared without them. "
             "A wear cost cuts the cycling (and the earnings) most where the battery "
             "cycles most.")

    rep.heading("Installed home battery prices, for comparison")
    rep.table(["", "EUR/kWh", "what", "how", "source"],
              [[r["label"], fmt(r["eur_per_kwh"]), r["what"], r["calculation"],
                f"[{r['source']}]({r['url']})"] for _, r in prices.iterrows()])
    rep.text("From `data/external/battery_prices.csv`. Retail prices change quickly "
             "(EUPD: about -47 % in two years).")

    rep.heading("Not swept, and why")
    rep.table(["choice", "why"], [[k, v] for k, v in rt.NOT_SWEPT.items()])

    rep.heading("Interpretation: what the results mean (the agent's reading)")
    rep.text("Written by the agent that built the analysis, as a proposal for a "
             "person to judge. Each verdict below is computed from the numbers above, "
             "so it changes if the numbers do; the wording around it is the agent's.")
    anomaly = None
    for day_text in pt.KNOWN_ANOMALIES.get(base["bidding_zone"], {}):
        d = daily_now[daily_now["day"] == pd.Timestamp(day_text).date()]
        if len(d):
            year = daily_now[daily_now["year"] == d.iloc[0]["year"]]
            anomaly = {"day": day_text, "eur": float(d.iloc[0]["profit_eur"]),
                       "year_eur": float(year["profit_eur"].sum())}
    claim_rows = rt.claims(table, base, prices, anomaly=anomaly)
    rep.table(["claim", "verdict", "evidence"], claim_rows)

    first = claim_rows[0] if claim_rows else None
    zone = table[table["group"] == "zone"]
    whole_fi = zone[zone["label"] == f"{base['bidding_zone']}, wholesale, wear 0"]
    best_zone = zone.loc[zone["break_even"].idxmax()] if len(zone) else None
    low = prices["eur_per_kwh"].min()
    if first and first[1].startswith("supported"):
        text = ("**Overall.** For the question we asked (a Finnish household battery "
                "that only buys from and sells to the grid at day-ahead prices), the "
                "answer is a robust no: no single change of assumption, and no "
                "combination of the favourable ones, brings the break-even price near "
                "what home batteries cost. The numbers are rough (see the limits "
                "below), but the gap is large enough that the conclusion does not "
                "depend on them.")
        if len(whole_fi) and best_zone is not None:
            w, w22 = whole_fi.iloc[0]["break_even"], whole_fi.iloc[0]["break_even_incl_2022"]
            fi_short = max(w, w22) < low
            text += (f" Without fees, the same battery in {base['bidding_zone']} would "
                     f"come to {fmt(w)} EUR/kWh ({fmt(w22)} with 2022), "
                     + (f"still below the cheapest home battery ({fmt(low)}): there the "
                        "price swings alone are not quite large enough either. "
                        if fi_short else
                        f"at or above the cheapest home battery ({fmt(low)}). ")
                     + f"In {best_zone['label'].split(',')[0]} it would come to "
                     f"{fmt(best_zone['break_even'])}"
                     + (", above that price: large enough swings do exist."
                        if best_zone["break_even"] >= low else "."))
        text += (" The two findings worth teaching are why: the fees and taxes on "
                 "buying swallow most of the price swings, and what is left comes from "
                 "a handful of extreme days.")
        rep.text(text)
    elif first:
        rep.text("**Overall.** The main claim is not supported under every scenario; "
                 "read the evidence column before drawing a conclusion.")

    rep.heading("What the results do not show")
    rep.bullets([
        "**Batteries that serve the home's own use.** Discharging into the home's own "
        "consumption saves the full buy price (fees and taxes included), so the fees "
        "no longer stand between buying and selling. That is a different question; "
        "these results say nothing about it. A 2026 University of Turku study of the "
        "solar self-consumption case also found home batteries unprofitable (break-even "
        "at most 185 EUR/kWh) ([press release](https://www.sttinfo.fi/tiedote/72081637/"
        "kotiakut-eivat-ole-viela-taloudellisesti-kannattavia-suomessa-oman-aurinkosahkon-"
        "varastointiin)).",
        "**Reserve markets.** Batteries can be paid for being available to Fingrid "
        "(e.g. FCR-D); Elisa, for example, estimates about 40 EUR a month from FCR-D "
        "for its home batteries ([Elisa](https://elisa.fi/kotiakku/)). Reserves can be "
        "combined with arbitrage and may be where the money is. Not modelled here "
        "(an extension with Fingrid data).",
        "**The future.** These are past prices. Battery prices are falling, fees and "
        "taxes can change, and more wind and solar may widen the price swings. The "
        "break-even price says what a battery would need to cost for the past to "
        "have paid; it is not a forecast.",
        "**Other markets and many batteries.** Only the day-ahead market is used "
        "(no intraday or balancing markets). One home battery does not move prices; "
        "many would narrow the very price swings they earn from.",
        "**Simplifications.** Today's distribution fee and margins for every year; "
        "fixed monthly fees left out; no tax on the household's sales income; wear "
        "only as a cost per kWh; no ageing over time, no standby losses.",
    ])

    rep.choices_in_effect(settings)
    rep.heading("What a person should check")
    rep.bullets([
        "The table: every scenario ran (no '-' in the headline columns), and the "
        "now-row equals step 05's answer.",
        "The direction of each change makes sense (e.g. a higher margin lowers the "
        "earnings, a cheaper night fee raises them).",
        "The claims: do you agree with the verdicts and with the wording? Which "
        "claim would you put in the paper, and which caveat next to it?",
        "Anything missing from 'What the results do not show'?",
    ])
    report = rep.write(variant)
    say(f"Break-even as chosen now: {fmt(now['break_even'])} EUR/kWh; "
        f"{len(claim_rows)} claims judged")
    say(f"Report written: {rel(report)}")


if __name__ == "__main__":
    run(main)
