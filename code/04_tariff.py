"""Step 04: what a household pays to buy and gets to sell, interval by interval.

Reads data/processed/prices.parquet (step 02) and the choices tariff,
distribution_tariff, buy_margin, sell_margin and roundtrip_efficiency.
Writes data/processed/tariff_prices.parquet (spot, buy and sell price per
interval), checks/04_tariff.md and figures/04_example_day.svg (or the same
under variants/<name>/).

Run:  python run_all.py --steps 04     (needs step 02 first)
"""

import matplotlib

matplotlib.use("Agg")  # draw to files only, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import describe_tools as dt  # noqa: E402
import tariff_tools as tt  # noqa: E402
from common import Report, output_dir, rel, run, say, start_step  # noqa: E402

STEP = "04_tariff"
COLORS = {"spot": "#257de0", "buy": "#f47230", "sell": "#00b894"}
TEXT, GRID = "#333333", "#e6e6e6"


def fmt(x, digits=2):
    return "-" if pd.isna(x) else f"{x:.{digits}f}"


def figure_day(day_rows, path, title):
    local = pd.DatetimeIndex(day_rows["time_utc"]).tz_convert(tt.HELSINKI)
    x = local.hour + local.minute / 60
    step = day_rows["minutes"].to_numpy() / 60
    edges = np.append(x, x[-1] + step[-1])
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ends = []
    for col, label in [("buy_eur_mwh", "buy"), ("spot", "spot"), ("sell_eur_mwh", "sell")]:
        values = day_rows[col].to_numpy()
        ax.stairs(values, edges, baseline=None, color=COLORS[label], linewidth=1.8,
                  label=label)
        ends.append((float(values[-1]), label))
    low, high = ax.get_ylim()
    gap, placed = 0.07 * (high - low), []
    for value, label in sorted(ends):  # line-end labels, pushed apart
        pos = max(value, placed[-1] + gap) if placed else value
        placed.append(pos)
        ax.text(edges[-1] + 0.2, pos, label, va="center", fontsize=8, color=TEXT)
    ax.set_xlim(0, 25.5)
    ax.set_xticks(range(0, 25, 3))
    ax.set_xlabel("hour of day, Helsinki time", fontsize=9)
    ax.set_title(title, loc="left", fontsize=10)
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, ncols=3, loc="upper center",
              bbox_to_anchor=(0.5, -0.2))
    fig.tight_layout()
    fig.savefig(path, format="svg", metadata={"Date": None})
    plt.close(fig)


def main():
    settings, variant = start_step(__doc__)
    src = output_dir("data/processed", variant) / "prices.parquet"
    if not src.exists():
        say(f"ERROR: {rel(src)} not found. Run step 02 first: python run_all.py --steps 02-04")
        raise SystemExit(2)
    df = pd.read_parquet(src)
    prices = tt.household_prices(df, settings)
    roundtrip = float(settings["roundtrip_efficiency"])

    out = prices[["time_utc", "day", "minutes"]].copy()
    out["spot"] = prices["price_eur_mwh"]
    out["buy_eur_mwh"] = prices["buy_eur_mwh"]
    out["sell_eur_mwh"] = prices["sell_eur_mwh"]
    path = output_dir("data/processed", variant) / "tariff_prices.parquet"
    out.to_parquet(path, index=False, engine="pyarrow", compression="zstd")

    # ------------------------------------------------------------- report
    zone, tariff = settings["bidding_zone"], settings["tariff"]
    rep = Report(STEP, "Household buy and sell prices")
    rep.text(f"Zone **{zone}**, tariff **{tariff}**. For each interval of step 02, the "
             "price a household pays when the battery charges (buy) and gets when "
             "it discharges into the grid (sell), in EUR/MWh (10 EUR/MWh = 1 c/kWh).")
    rep.text("`buy = (spot + buy margin + distribution fee + electricity tax) x (1 + VAT)`  \n"
             "`sell = spot - sell margin - feed-in fee`")
    if zone != "FI" and tariff != "wholesale":
        rep.text(f"WARNING: these are Finnish fees and taxes applied to {zone}. "
                 "For other zones only tariff=wholesale is meaningful.")

    rep.heading("The parts, and where they come from")
    if tariff == "wholesale":
        rep.text("Tariff `wholesale`: buy = sell = spot; no fees, no taxes, no VAT.")
    else:
        law = tt.load_law()
        dist = tt.load_distribution(settings["distribution_tariff"])
        rows = []
        for _, r in law.iterrows():
            to = "onwards" if r["valid_to"].year == 2099 else f"to {r['valid_to'].date()}"
            value = f"{r['value'] * 100:g} %" if r["item"] == "vat" else f"{r['value']:g} {r['unit']}"
            if r["item"] == "electricity_tax" and tariff == "household_no_tax":
                value += " (not applied: household_no_tax)"
            rows.append([r["item"].replace("_", " "), f"{r['valid_from'].date()} {to}",
                         value, f"[source]({r['url']})"])
        night = ("" if dist["day_fee"] == dist["night_fee"] else
                 f"; {dist['night_fee']:g} at night {int(dist['night_from']):02d}-"
                 f"{int(dist['night_to']):02d}")
        rows += [
            ["distribution fee", f"{dist['company']}, {dist['product']}, from {dist['valid_from']}",
             f"{dist['day_fee']:g} c/kWh excl. VAT{night}", f"[source]({dist['url']})"],
            ["feed-in fee", "small producers", f"{dist['feed_in_fee']:g} c/kWh",
             f"[source]({dist['url']})"],
            ["buy margin", "choice buy_margin", f"{settings['buy_margin']} c/kWh excl. VAT",
             "see notes/sources.md"],
            ["sell margin", "choice sell_margin", f"{settings['sell_margin']} c/kWh",
             "see notes/sources.md"],
        ]
        rep.table(["part", "valid", "value", "source"], rows)
        rep.text("Simplifications: the distribution fee and the margins are today's, "
                 "applied to every year; fixed monthly fees are left out, because the "
                 "household pays them with or without a battery. Selling: a private "
                 "household charges no VAT and pays no electricity tax on what it sells.")

    rep.heading("A worked example")
    last = prices.iloc[-1]
    rows = []
    for spot in (0.0, 50.0, 100.0):
        buy = (spot + last["buy_margin"] + last["distribution"] + last["tax"]) * (1 + last["vat"])
        sell = spot - last["sell_margin"] - last["feed_in"]
        rows.append([fmt(spot), fmt(buy), fmt(sell), fmt(buy - sell)])
    rep.text(f"With the rates of the last day in the data ({last['day']}, daytime):")
    rep.table(["spot", "buy", "sell", "gap buy - sell"], rows)
    gap0 = float(rows[0][3])
    rep.text(f"To earn anything, the battery must sell at a spot price at least "
             f"{fmt(gap0, 0)} EUR/MWh above the one it bought at (more when prices are "
             f"high, because of the VAT on spot), plus the losses (round trip "
             f"{roundtrip:.0%}). For comparison: step 03 found a mean daily 2-hour "
             "spread of about 98 EUR/MWh for FI over 2022-2026.")

    rep.heading("Per year")
    year = prices["day"].map(lambda d: d.year)
    w = prices["minutes"]

    def wmean(col):
        return (prices[col] * w).groupby(year).sum() / w.groupby(year).sum()

    possible = prices.groupby("day").apply(
        lambda g: tt.trade_possible(g["buy_eur_mwh"].to_numpy(), g["sell_eur_mwh"].to_numpy(),
                                    roundtrip), include_groups=False)
    possible_share = possible.groupby(possible.index.map(lambda d: d.year)).mean()
    table = pd.DataFrame({"spot": wmean("price_eur_mwh"), "buy": wmean("buy_eur_mwh"),
                          "sell": wmean("sell_eur_mwh")})
    rep.table(["year", "mean spot", "mean buy", "mean sell", "mean gap", "days a trade can pay"],
              [[y, fmt(r.spot), fmt(r.buy), fmt(r.sell), fmt(r.buy - r.sell),
                f"{100 * possible_share[y]:.0f} %"] for y, r in table.iterrows()])
    rep.text("'Days a trade can pay': days where the best selling price, after the "
             "round-trip losses, is above the cheapest buying price. On other days the "
             "battery should do nothing, and step 05 does not need to optimise them.")
    rep.text(f"EXPECT, from the worked example: a gap of about {fmt(gap0, 0)} EUR/MWh "
             f"plus the VAT share of the spot price, so the largest gap in the "
             "year with the highest prices (2022 for FI). With tariff=wholesale the "
             "gap is 0 and a trade can pay on almost every day.")

    rep.heading("A typical day")
    day, spread2 = dt.typical_day(df)
    plt.rcParams["svg.hashsalt"] = "elec-demo"  # fixed ids: same file each run
    figure_day(prices[prices["day"] == day].assign(spot=lambda d: d["price_eur_mwh"]),
               output_dir("figures", variant) / "04_example_day.svg",
               f"Spot, buy and sell prices on {day}, EUR/MWh")
    rep.text(f"{day}: the day with the median 2-hour spot spread of its year "
             f"({fmt(spread2)} EUR/MWh).")
    rep.text("![04_example_day.svg](../figures/04_example_day.svg)")
    rep.text("EXPECT: buy lies far above spot (fees, tax, VAT) and moves a little "
             "more than spot (VAT on spot); sell lies just below spot.")

    rep.heading(f"The output file: `{rel(path)}`")
    rep.table(["column", "meaning"], [
        ["time_utc, day, minutes", "as in step 02"],
        ["spot", "day-ahead price, EUR/MWh"],
        ["buy_eur_mwh", "what the household pays per MWh it takes from the grid"],
        ["sell_eur_mwh", "what the household gets per MWh it feeds into the grid"],
    ])
    rep.text(f"{len(out)} rows.")
    rep.choices_in_effect(settings)
    rep.heading("What a person should check")
    rep.bullets([
        "The parts: each value matches its source.",
        "The worked example: buy = (spot + parts) x (1 + VAT), by hand.",
        "Per year: the gap is the size the worked example suggests.",
        "The typical day looks like a normal day, and the three lines sit where EXPECT says.",
    ])
    report = rep.write(variant)
    say(f"{zone}, {tariff}: buy and sell prices for {out['day'].nunique()} days -> {rel(path)}")
    say(f"Report written: {rel(report)}")


if __name__ == "__main__":
    run(main)
