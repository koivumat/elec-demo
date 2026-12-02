"""Step 07: figures and numbers for the slides (slides/slides.tex).

Reads the outputs of steps 02-06 and writes:
- figures/07_*.pdf            slide-sized figures (pdflatex cannot use SVG)
- results/07_numbers.tex      every number on the slides, as LaTeX macros
- checks/07_slides.md         each number with the file it comes from
(non-default runs: the same under variants/<name>/).
Nothing on the slides is typed by hand: rerun this step and recompile, and
the slides follow the results.

Run:  python run_all.py --steps 07 --latex      (needs steps 02-06 first)
"""

import matplotlib

matplotlib.use("Agg")  # draw to files only, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import battery_tools as bt  # noqa: E402
import describe_tools as dt  # noqa: E402
import robustness_tools as rt  # noqa: E402
import tariff_tools as tt  # noqa: E402
from common import ROOT, ZONE_COLORS, Report, output_dir, rel, run, say, start_step  # noqa: E402

STEP = "07_slides"
TARIFF_COLORS = {"household": "#257de0", "household_no_tax": "#f47230",
                 "wholesale": "#00b894"}
TARIFF_NAMES = {"household": "household", "household_no_tax": "household, no electricity tax",
                "wholesale": "wholesale (spot both ways)"}
TEXT, GRID, BAND, BLUE = "#333333", "#e6e6e6", "#f2a600", "#257de0"
SIZE = (5.6, 2.3)  # inches: full slide width, room for a title and one line


def setup():
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 8,
                         "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
                         "pdf.fonttype": 42, "svg.hashsalt": "elec-demo"})


def style(ax, grid="y"):
    ax.grid(axis=grid, color=GRID, linewidth=0.6)
    ax.spines[["top", "right"]].set_visible(False)


def save(fig, path):
    fig.tight_layout(pad=0.3)
    fig.savefig(path, format="pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def end_labels(ax, ends, x, gap_share=0.06):
    """Labels at line ends, pushed apart."""
    low, high = ax.get_ylim()
    placed = []
    for value, label in sorted(ends):
        pos = max(value, placed[-1] + gap_share * (high - low)) if placed else value
        placed.append(pos)
        ax.text(x, pos, label, va="center", fontsize=7, color=TEXT)


def hours_axis(ax):
    ax.set_xticks(range(0, 25, 6))
    ax.set_xlim(0, 25.8)
    ax.set_xlabel("hour of day, Helsinki time")


# ------------------------------------------------------------- figures


def fig_zone_prices(every, path):
    fig, ax = plt.subplots(figsize=SIZE)
    ends = []
    for zone, g in every.groupby("zone", observed=True, sort=False):
        month = (pd.DatetimeIndex(g["time_utc"]).tz_convert("Europe/Helsinki")
                 .tz_localize(None).to_period("M").to_timestamp())
        m = ((g["price_eur_mwh"] * g["minutes"]).groupby(month).sum()
             / g["minutes"].groupby(month).sum())
        ax.plot(m.index, m.to_numpy(), color=ZONE_COLORS[zone], linewidth=1.5)
        ends.append((float(m.iloc[-1]), zone))
    end_labels(ax, ends, m.index[-1] + pd.Timedelta(days=25))
    ax.axhline(0, color="#999999", linewidth=0.6)
    ax.set_ylabel("EUR/MWh, monthly mean")
    style(ax)
    save(fig, path)


def fig_hour_profile(prices, path):
    profile = dt.hour_profile(prices)
    years = list(profile.columns)
    ramp = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]
    idx = np.linspace(0, len(ramp) - 1, len(years)).round().astype(int)
    fig, ax = plt.subplots(figsize=SIZE)
    ends = []
    for y, i in zip(years, idx):
        ax.plot(profile.index, profile[y], color=ramp[i], linewidth=1.5)
        ends.append((float(profile[y].iloc[-1]), str(y)))
    end_labels(ax, ends, 23.4)
    hours_axis(ax)
    ax.set_ylabel("EUR/MWh, mean")
    style(ax)
    save(fig, path)


def stairs(ax, g, column, color, label=None):
    local = pd.DatetimeIndex(g["time_utc"]).tz_convert(tt.HELSINKI)
    x = np.asarray(local.hour + local.minute / 60, float)
    edges = np.append(x, x[-1] + g["minutes"].iloc[-1] / 60)
    ax.stairs(g[column].to_numpy(), edges, baseline=None, color=color, linewidth=1.6,
              label=label)
    return edges


def fig_example_day(day_rows, path):
    fig, ax = plt.subplots(figsize=SIZE)
    ends = []
    for col, label, color in [("buy_eur_mwh", "buy", "#f47230"), ("spot", "spot", BLUE),
                              ("sell_eur_mwh", "sell", "#00b894")]:
        edges = stairs(ax, day_rows, col, color)
        ends.append((float(day_rows[col].iloc[-1]), label))
    end_labels(ax, ends, edges[-1] + 0.2, gap_share=0.08)
    hours_axis(ax)
    ax.set_ylabel("EUR/MWh")
    style(ax)
    save(fig, path)


def fig_best_day(day_rows, result, battery, path):
    fig, (a, b) = plt.subplots(1, 2, figsize=SIZE)
    edges = stairs(a, day_rows, "buy_eur_mwh", "#f47230", "buy")
    stairs(a, day_rows, "sell_eur_mwh", "#00b894", "sell")
    a.set_ylabel("EUR/MWh")
    a.legend(frameon=False, loc="upper left")
    b.plot(edges, result["soc_kwh"], color=BLUE, linewidth=1.6)
    b.fill_between(edges, 0, result["soc_kwh"], color=BLUE, alpha=0.15, linewidth=0)
    b.set_ylim(0, battery.kwh * 1.05)
    b.set_ylabel("stored, kWh")
    for ax in (a, b):
        hours_axis(ax)
        ax.set_xlim(0, 24.5)
        style(ax)
    save(fig, path)


def fig_yearly(yearly, path):
    years = sorted(yearly["year"].unique())
    x = np.arange(len(years))
    fig, ax = plt.subplots(figsize=SIZE)
    for i, t in enumerate(TARIFF_NAMES):
        v = yearly[yearly["tariff"] == t].set_index("year")["profit_eur"].reindex(years)
        ax.bar(x - 0.3 + 0.3 * i, v.to_numpy(), width=0.27, color=TARIFF_COLORS[t],
               label=TARIFF_NAMES[t])
    full = yearly.groupby("year")["full_year"].all()
    ax.set_xticks(x, [f"{y}" + ("" if full[y] else " (Jan-Oct)") for y in years])
    ax.set_ylabel("EUR a year, 10 kWh battery")
    ax.legend(frameon=False, loc="upper right")
    style(ax)
    save(fig, path)


def fig_concentration(daily, path):
    p = np.sort(daily["profit_eur"].to_numpy())[::-1]
    fig, ax = plt.subplots(figsize=SIZE)
    ax.plot(np.arange(1, len(p) + 1) / len(p) * 100, np.cumsum(p) / p.sum() * 100,
            color=BLUE, linewidth=1.8)
    ax.plot([0, 100], [0, 100], color="#999999", linewidth=0.8, linestyle="--")
    ax.axvline(10, color=GRID, linewidth=1)
    ax.set_xlabel("share of days, best first (%)")
    ax.set_ylabel("share of earnings (%)")
    style(ax, grid="both")
    save(fig, path)


def fig_robustness(table, now_be, prices, path):
    one = table[table["group"] == "one choice"].copy()
    one = one[~one["changes"].str.startswith("tariff=")]
    now_years = table.loc[table["group"] == "now", "years"].iloc[0]
    one = one[one["years"] == now_years]  # other years: not comparable (step 06)
    one["choice"] = one["changes"].str.split("=").str[0]
    span = one.groupby("choice")["break_even"].agg(["min", "max"])
    span["min"] = span["min"].clip(upper=now_be)
    span["max"] = span["max"].clip(lower=now_be)
    span["width"] = span["max"] - span["min"]
    span = span.sort_values(["width", "max"], kind="stable")  # widest on top
    combined = table[table["group"] == "combined"].set_index("label")["break_even"]
    labels = list(span.index) + ["all favourable at once", "all unfavourable at once"]
    fig, ax = plt.subplots(figsize=(5.6, 2.9))
    low, high = prices["eur_per_kwh"].min(), prices["eur_per_kwh"].max()
    ax.axvspan(low, high, color=BAND, alpha=0.25, linewidth=0)
    y = np.arange(len(labels))
    ax.hlines(y[:len(span)], span["min"], span["max"], color=BLUE, linewidth=4)
    ax.plot([combined["favourable for the household"], combined["unfavourable for the household"]],
            y[len(span):], "o", color=BLUE, markersize=5)
    ax.axvline(now_be, color="#999999", linewidth=1, linestyle="--")
    ax.set_yticks(y, [s.replace("_", " ") for s in labels], fontsize=7)
    ax.set_xlim(0, high * 1.05)
    ax.text(low + 5, len(labels) - 0.6, "home batteries cost", fontsize=7, color=TEXT)
    ax.set_xlabel("break-even battery price, EUR/kWh")
    style(ax, grid="x")
    save(fig, path)


def fig_zones(table, prices, path):
    zone = table[table["group"] == "zone"]
    zones = list(dict.fromkeys(z.split(",")[0] for z in zone["label"]))
    x = np.arange(len(zones))
    fig, ax = plt.subplots(figsize=SIZE)
    low, high = prices["eur_per_kwh"].min(), prices["eur_per_kwh"].max()
    ax.axhspan(low, high, color=BAND, alpha=0.25, linewidth=0)
    values = [zone.loc[zone["label"] == f"{z}, wholesale, wear 0", "break_even"].iloc[0]
              for z in zones]
    bars = ax.bar(x, values, width=0.55, color=[ZONE_COLORS[z] for z in zones])
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, v, f"{v:.0f}", ha="center", va="bottom",
                fontsize=8, color=TEXT)
    ax.set_xticks(x, zones)
    ax.set_ylabel("break-even, EUR/kWh")
    ax.text(len(zones) - 0.6, high, "home batteries cost", fontsize=7, color=TEXT,
            ha="right", va="bottom")
    style(ax)
    save(fig, path)


# ----------------------------------------------------------------- main


def main():
    settings, variant = start_step(__doc__)
    folder = output_dir("data/processed", variant)
    results = output_dir("results", variant)
    needed = [folder / "prices.parquet", folder / "prices_all_zones.parquet",
              folder / "tariff_prices.parquet", results / "05_headline.csv",
              results / "05_yearly.csv", results / "05_daily.csv",
              results / "06_scenarios.csv", results / "03_yearly.csv"]
    missing = [rel(p) for p in needed if not p.exists()]
    if missing:
        say("ERROR: missing " + ", ".join(missing) + ". Run steps 02-06 first.")
        raise SystemExit(2)

    prices = pd.read_parquet(folder / "prices.parquet")
    every = pd.read_parquet(folder / "prices_all_zones.parquet")
    tariff = pd.read_parquet(folder / "tariff_prices.parquet")
    head = pd.read_csv(results / "05_headline.csv")
    yearly = pd.read_csv(results / "05_yearly.csv")
    daily = pd.read_csv(results / "05_daily.csv", parse_dates=["day"])
    scen = pd.read_csv(results / "06_scenarios.csv", dtype={"years": str})
    y03 = pd.read_csv(results / "03_yearly.csv", index_col=0)
    bprices = rt.battery_prices()
    battery = bt.Battery.from_settings(settings)
    start = int(settings["headline_from"])

    setup()
    figs = output_dir("figures", variant)
    fig_zone_prices(every, figs / "07_zone_prices.pdf")
    fig_hour_profile(prices, figs / "07_hour_profile.pdf")
    typical, _ = dt.typical_day(prices)
    fig_example_day(tariff[tariff["day"] == typical], figs / "07_example_day.pdf")
    best = daily.loc[daily["profit_eur"].idxmax(), "day"].date()
    g = tariff[tariff["day"] == best]
    best_result = bt.solve_day(g["buy_eur_mwh"], g["sell_eur_mwh"], g["minutes"], battery)
    fig_best_day(g, best_result, battery, figs / "07_best_day.pdf")
    fig_yearly(yearly, figs / "07_yearly_earnings.pdf")
    fig_concentration(daily[daily["day"].dt.year >= start], figs / "07_concentration.pdf")
    now = scen[scen["group"] == "now"].iloc[0]
    fig_robustness(scen, now["break_even"], bprices, figs / "07_robustness.pdf")
    fig_zones(scen, bprices, figs / "07_zones.pdf")

    # ----------------------------------------------------- the numbers
    def h(t, frm, col):
        return float(head[(head["tariff"] == t) & (head["from"] == frm)][col].iloc[0])

    one_hh = tt.household_prices(pd.DataFrame({
        "time_utc": [pd.Timestamp(prices["time_utc"].max())], "price_eur_mwh": [0.0],
        "minutes": [60]}), {**settings, "tariff": "household"}).iloc[0]
    # household scenarios: as in step 06 (not distribution_tariff=..., which
    # also contains the text "tariff=")
    house = scen[scen["group"].isin(["now", "one choice", "combined"])
                 & ~scen["changes"].str.contains("tariff=household_no_tax|tariff=wholesale")]
    zones = scen[(scen["group"] == "zone") & scen["label"].str.endswith("wear 0")]
    top_zone = zones.loc[zones["break_even"].idxmax()]
    head_years = [int(y) for y in str(now["years"]).split()]
    spread2 = y03.loc[[y for y in head_years if y in y03.index], "mean_spread_2h"].mean()
    whole_now = h("wholesale", start, "mean_profit_eur")
    numbers = [
        ("NDays", f"{prices['day'].nunique()}", "data/processed/prices.parquet", "days"),
        ("FirstDay", f"{prices['day'].min():%-d %b %Y}", "data/processed/prices.parquet", "first day"),
        ("LastDay", f"{prices['day'].max():%-d %b %Y}", "data/processed/prices.parquet", "last day"),
        ("NZones", f"{every['zone'].nunique()}", "data/processed/prices_all_zones.parquet", "zones"),
        ("HeadYears", f"{head_years[0]}--{head_years[-1]}", "results/06_scenarios.csv", "years"),
        ("SpreadTwo", f"{spread2:.0f}", "results/03_yearly.csv", "mean_spread_2h, headline years"),
        ("Gap", f"{one_hh['buy_eur_mwh'] - one_hh['sell_eur_mwh']:.0f}",
         "tariff_tools.household_prices", "buy - sell at spot 0, last day"),
        ("HouseEUR", f"{h('household', start, 'mean_profit_eur'):.0f}", "results/05_headline.csv", "household"),
        ("HouseBE", f"{h('household', start, 'break_even_eur_per_kwh'):.0f}", "results/05_headline.csv", "household"),
        ("NoTaxEUR", f"{h('household_no_tax', start, 'mean_profit_eur'):.0f}", "results/05_headline.csv", "household_no_tax"),
        ("NoTaxBE", f"{h('household_no_tax', start, 'break_even_eur_per_kwh'):.0f}", "results/05_headline.csv", "household_no_tax"),
        ("WholeEUR", f"{whole_now:.0f}", "results/05_headline.csv", "wholesale"),
        ("WholeBE", f"{h('wholesale', start, 'break_even_eur_per_kwh'):.0f}", "results/05_headline.csv", "wholesale"),
        ("HouseEURtwo", f"{h('household', 2022, 'mean_profit_eur'):.0f}", "results/05_headline.csv", "household, from 2022"),
        ("FeeShare", f"{100 * (1 - h('household', start, 'mean_profit_eur') / whole_now):.0f}",
         "results/05_headline.csv", "1 - household / wholesale"),
        ("PriceLow", f"{bprices['eur_per_kwh'].min():.0f}", "data/external/battery_prices.csv", "cheapest"),
        ("PriceHigh", f"{bprices['eur_per_kwh'].max():.0f}", "data/external/battery_prices.csv", "dearest"),
        ("NScen", f"{len(scen)}", "results/06_scenarios.csv", "rows"),
        ("MaxHouseBE", f"{house[['break_even', 'break_even_incl_2022']].max(axis=1).max():.0f}",
         "results/06_scenarios.csv", "household scenarios, max incl. 2022"),
        ("ShortBy", f"{bprices['eur_per_kwh'].min() / house[['break_even', 'break_even_incl_2022']].max(axis=1).max():.1f}",
         "battery_prices.csv / 06_scenarios.csv", "cheapest battery / best household break-even"),
        ("TopShare", f"{100 * now['top10_share']:.0f}", "results/06_scenarios.csv", "top10_share, as chosen now"),
        ("TradedShare", f"{100 * now['days_traded_share']:.0f}", "results/06_scenarios.csv", "days_traded_share"),
        ("TopZone", top_zone["label"].split(",")[0], "results/06_scenarios.csv", "zone with highest wholesale break-even"),
        ("TopZoneBE", f"{top_zone['break_even']:.0f}", "results/06_scenarios.csv", "its break-even"),
        ("BestDay", f"{best:%-d %B %Y}", "results/05_daily.csv", "day with highest profit"),
        ("BestDayEUR", f"{best_result['profit_eur']:.0f}", "battery_tools.solve_day", "profit on that day"),
        ("BatKWh", f"{battery.kwh:g}", "choices", "battery_kwh"),
        ("BatKW", f"{battery.kw:g}", "choices", "battery_kw"),
        ("RoundTrip", f"{100 * battery.roundtrip:.0f}", "choices", "roundtrip_efficiency"),
        ("Life", settings["lifetime_years"], "choices", "lifetime_years"),
        ("Rate", f"{100 * float(settings['discount_rate']):g}", "choices", "discount_rate"),
    ]
    tex = results / "07_numbers.tex"
    with open(tex, "w", encoding="utf-8", newline="\n") as f:
        f.write("% Written by code/07_slides.py from the results. Do not edit by hand.\n")
        for name, value, _, _ in numbers:
            f.write(f"\\newcommand{{\\{name}}}{{{value}}}\n")

    rep = Report(STEP, "Slides: figures and numbers")
    rep.text("Every number on the slides comes from a macro in "
             f"`{rel(tex)}`, written here from the results. Compile the slides "
             "with `python run_all.py --latex`; the compiled `slides/slides.pdf` is "
             "committed.")
    rep.heading("Numbers on the slides, and where they come from")
    rep.table(["macro", "value", "from", "what"],
              [[f"`\\{n}`", v, f"`{s}`", w] for n, v, s, w in numbers])
    rep.heading("Figures")
    rep.table(["file", "shows"], [
        ["07_zone_prices.pdf", "monthly mean price per zone"],
        ["07_hour_profile.pdf", "FI mean price by hour of day, per year"],
        ["07_example_day.pdf", f"spot, buy and sell prices on the typical day {typical}"],
        ["07_best_day.pdf", f"prices and stored energy on the best day {best}"],
        ["07_yearly_earnings.pdf", "earnings per year for the three tariffs"],
        ["07_concentration.pdf", "cumulative share of earnings, best days first"],
        ["07_robustness.pdf", "range of the break-even price when each choice changes"],
        ["07_zones.pdf", "wholesale break-even per zone"],
    ])
    rep.text("The same figures as in the check reports of steps 01-06, redrawn at "
             "slide size; the numbers behind them are the same files.")
    rep.choices_in_effect(settings)
    rep.heading("What a person should check")
    rep.bullets([
        "The numbers above match the check reports of steps 03-06.",
        "In `slides/slides.pdf`: every slide is readable from the back of a room, "
        "and nothing is said that the check reports do not support.",
    ])
    report = rep.write(variant)
    say(f"{len(numbers)} numbers -> {rel(tex)}; 8 figures")
    say(f"Report written: {rel(report)}")


if __name__ == "__main__":
    run(main)
