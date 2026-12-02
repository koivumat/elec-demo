"""Step 08: numbers, tables and references for the paper (paper/paper.tex).

Reads the outputs of steps 02-07 and data/external/references.csv, writes:
- results/08_numbers.tex        numbers in the text, as LaTeX macros
- results/08_tab_*.tex          the paper's tables
- results/08_references.tex     the bibliography (from references.csv)
- checks/08_paper.md            each number's source, and every reference
                                with how it was checked (flags the ones not
                                fully verified)
The figures are the slide figures of step 07 (figures/07_*.pdf). Nothing
in the paper is typed by hand.

Run:  python run_all.py --steps 08 --latex      (needs steps 02-07 first)
"""

import pandas as pd

import describe_tools as dt
import robustness_tools as rt
import tariff_tools as tt
from common import ROOT, Report, output_dir, rel, run, say, start_step

STEP = "08_paper"
REFERENCES = ROOT / "data" / "external" / "references.csv"


def tex_escape(text):
    return str(text).replace("%", "\\%").replace("_", "\\_").replace("&", "\\&")


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def table(columns, rows, align):
    """A booktabs tabular as text."""
    lines = ["\\begin{tabular}{" + align + "}", "\\toprule",
             " & ".join(columns) + " \\\\", "\\midrule"]
    lines += [" & ".join(str(c) for c in r) + " \\\\" for r in rows]
    lines += ["\\bottomrule", "\\end{tabular}", ""]
    return "% Written by code/08_paper.py from the results. Do not edit by hand.\n" + "\n".join(lines)


def f0(x):
    return "--" if pd.isna(x) else f"{x:,.0f}".replace(",", "\\,")


def f2(x):
    return "--" if pd.isna(x) else f"{x:.2f}"


def main():
    settings, variant = start_step(__doc__)
    folder = output_dir("data/processed", variant)
    results = output_dir("results", variant)
    needed = [folder / "prices.parquet", results / "05_headline.csv", results / "05_yearly.csv",
              results / "06_scenarios.csv", results / "03_benchmarks.csv",
              results / "07_numbers.tex"]
    missing = [rel(p) for p in needed if not p.exists()]
    if missing:
        say("ERROR: missing " + ", ".join(missing) + ". Run steps 02-07 first.")
        raise SystemExit(2)

    prices = pd.read_parquet(folder / "prices.parquet")
    head = pd.read_csv(results / "05_headline.csv")
    yearly = pd.read_csv(results / "05_yearly.csv")
    scen = pd.read_csv(results / "06_scenarios.csv", dtype={"years": str})
    bench = pd.read_csv(results / "03_benchmarks.csv")
    refs = pd.read_csv(REFERENCES)
    start = int(settings["headline_from"])
    now = scen[scen["group"] == "now"].iloc[0]
    head_years = [int(y) for y in str(now["years"]).split()]
    sources = []  # (macro or table, from, what)

    # ---------------------------------------------------- table: tariff parts
    law = tt.load_law()
    dist = tt.load_distribution(settings["distribution_tariff"])
    vat_rows = [f"{r['value'] * 100:g}\\,\\% from {r['valid_from']:%-d %b %Y}"
                for _, r in law[law["item"] == "vat"].iterrows()]
    tax_rows = [f"{r['value']:g} c/kWh from {r['valid_from']:%-d %b %Y}"
                for _, r in law[law["item"] == "electricity_tax"].iterrows()]
    t_tariff = table(["part", "value", "source"], [
        ["VAT", "; ".join(vat_rows), "\\citet{vero2026}"],
        ["electricity tax", "; ".join(tax_rows), "\\citet{vero2026}"],
        ["distribution fee", f"{dist['day_fee']:g} c/kWh ({tex_escape(dist['company'])})",
         "\\citet{caruna2024}"],
        ["retail margin, buying", f"{settings['buy_margin']} c/kWh", "low-cost offer"],
        ["retail margin, selling", f"{settings['sell_margin']} c/kWh", "typical range 0.2--0.6"],
        ["feed-in fee", f"{dist['feed_in_fee']:g} c/kWh", "\\citet{caruna2024}"],
    ], "lp{0.34\\textwidth}l")
    write(results / "08_tab_tariff.tex", t_tariff)
    sources.append(["08_tab_tariff.tex", "data/external/tariff_law.csv, distribution_tariffs.csv, choices",
                    "tariff parts"])

    # ---------------------------------------------------- table: benchmarks
    b = bench[bench["measure"] == "mean_price"].dropna(subset=["ours"])
    t_bench = table(["zone", "year", "published", "ours", "source"],
                    [[r["zone"], int(r["year"]), f2(r["comparable"]), f2(r["ours"]),
                      tex_escape(r["source"].split(":")[0].split(" (")[0])]
                     for _, r in b.iterrows()], "lrrrl")
    write(results / "08_tab_benchmarks.tex", t_bench)
    sources.append(["08_tab_benchmarks.tex", "results/03_benchmarks.csv", "yearly mean prices"])

    # ---------------------------------------------------- table: main results
    names = {"household": "household", "household_no_tax": "household, no electricity tax",
             "wholesale": "wholesale (spot both ways)"}
    rows = []
    for t, label in names.items():
        h = head[head["tariff"] == t].set_index("from")
        y = yearly[(yearly["tariff"] == t) & yearly["year"].isin(head_years)]
        rows.append([label, f0(h.loc[start, "mean_profit_eur"]), f0(h.loc[2022, "mean_profit_eur"]),
                     f0(h.loc[start, "break_even_eur_per_kwh"]),
                     f0(h.loc[2022, "break_even_eur_per_kwh"]),
                     f0(y["full_cycles"].mean()),
                     f"{100 * y['days_traded'].sum() / y['days'].sum():.0f}\\,\\%"])
    t_results = table(["prices", "\\multicolumn{2}{c}{EUR a year}", "\\multicolumn{2}{c}{break-even EUR/kWh}",
                       "cycles", "days"], rows, "lrrrrrr")
    t_results = t_results.replace(
        "\\midrule", " & " + f"{head_years[0]}--{head_years[-1]} & 2022--{head_years[-1]} & "
        f"{head_years[0]}--{head_years[-1]} & 2022--{head_years[-1]} & a year & traded \\\\\n\\midrule", 1)
    write(results / "08_tab_results.tex", t_results)
    sources.append(["08_tab_results.tex", "results/05_headline.csv, 05_yearly.csv", "main results"])

    # ---------------------------------------------------- table: robustness
    one = scen[(scen["group"].isin(["one choice", "economics"]))
               & (scen["years"] == now["years"])
               & ~scen["changes"].str.startswith("tariff=")].copy()
    one["choice"] = one["changes"].str.split("=").str[0]
    one["value"] = one["changes"].str.split("=").str[1]
    rows = []
    for choice, g in one.groupby("choice", sort=False):
        g = g.sort_values("break_even")
        alts = "; ".join(f"{tex_escape(v)}: {f0(x)}" for v, x in zip(g["value"], g["break_even"]))
        rows.append([tex_escape(choice), tex_escape(settings[choice]), alts,
                     f0((g["break_even"] - now["break_even"]).abs().max())])
    rows.sort(key=lambda r: -float(r[3].replace("\\,", "")))
    comb = scen[scen["group"] == "combined"].set_index("label")
    rows.append(["all favourable at once", "", f0(comb.loc["favourable for the household", "break_even"]), ""])
    rows.append(["all unfavourable at once", "", f0(comb.loc["unfavourable for the household", "break_even"]), ""])
    t_robust = table(["choice", "now", "alternatives: break-even EUR/kWh", "largest change"], rows,
                     "llp{0.36\\textwidth}r")
    write(results / "08_tab_robustness.tex", t_robust)
    sources.append(["08_tab_robustness.tex", "results/06_scenarios.csv", "one change at a time"])

    zone = scen[scen["group"] == "zone"].copy()
    zone["zone"] = zone["label"].str.split(",").str[0]
    zone["wear"] = zone["label"].str.split("wear ").str[1]
    zt = zone.pivot_table(index="zone", columns="wear", values="break_even", sort=False)
    t_zones = table(["zone", "no wear cost", "wear 0.02 EUR/kWh"],
                    [[z, f0(r["0"]), f0(r["0.02"])] for z, r in zt.iterrows()], "lrr")
    write(results / "08_tab_zones.tex", t_zones)
    sources.append(["08_tab_zones.tex", "results/06_scenarios.csv", "wholesale break-even by zone"])

    # ---------------------------------------------------- numbers in the text
    profile = dt.hour_profile(prices)
    pooled = profile.mean(axis=1)
    morning, evening = pooled.loc[5:12].idxmax(), pooled.loc[13:23].idxmax()
    house = scen[scen["group"].isin(["now", "one choice", "combined"])
                 & ~scen["changes"].str.contains("tariff=household_no_tax|tariff=wholesale")]
    model = scen[scen["changes"].str.split("=").str[0].isin(rt.MODELLING)
                 & (scen["group"] == "one choice")]
    whole_fi = scen[scen["label"] == f"{settings['bidding_zone']}, wholesale, wear 0"].iloc[0]
    whole_fi_wear = scen[scen["label"] == f"{settings['bidding_zone']}, wholesale, wear 0.02"].iloc[0]
    exact = int(((b["ours"] - b["comparable"]).abs() < 0.015).sum())
    numbers = [
        ("CheapHour", f"{int(pooled.idxmin()):02d}", "data/processed/prices.parquet", "cheapest hour (Helsinki)"),
        ("MorningPeak", f"{int(morning):02d}", "data/processed/prices.parquet", "dearest morning hour"),
        ("EveningPeak", f"{int(evening):02d}", "data/processed/prices.parquet", "dearest evening hour"),
        ("NBench", f"{len(b)}", "results/03_benchmarks.csv", "published yearly means compared"),
        ("NBenchExact", f"{exact}", "results/03_benchmarks.csv", "of them within 0.01 EUR/MWh"),
        ("BenchMaxDiff", f"{(b['ours'] - b['comparable']).abs().max():.2f}", "results/03_benchmarks.csv",
         "largest difference, EUR/MWh"),
        ("WholeBEtwo", f0(head[(head['tariff'] == 'wholesale') & (head['from'] == 2022)]['break_even_eur_per_kwh'].iloc[0]),
         "results/05_headline.csv", "wholesale break-even incl. 2022"),
        ("WholeWearBE", f0(whole_fi_wear["break_even"]), "results/06_scenarios.csv", "FI wholesale, wear 0.02"),
        ("FavBE", f0(comb.loc["favourable for the household", "break_even"]), "results/06_scenarios.csv", "favourable"),
        ("UnfavBE", f0(comb.loc["unfavourable for the household", "break_even"]), "results/06_scenarios.csv", "unfavourable"),
        ("ModelShift", f"{100 * (model['break_even'] / now['break_even'] - 1).abs().max():.0f}",
         "results/06_scenarios.csv", "largest relative change from a modelling detail"),
        ("NHouseScen", f"{len(house)}", "results/06_scenarios.csv", "household scenarios"),
        ("Annuity", f"{float(__import__('battery_tools').annuity_factor(float(settings['lifetime_years']), float(settings['discount_rate']))):.2f}",
         "battery_tools.annuity_factor", "annuity factor"),
        ("WholeFIBE", f0(whole_fi["break_even"]), "results/06_scenarios.csv", "FI wholesale, wear 0"),
    ]
    tex = results / "08_numbers.tex"
    write(tex, "% Written by code/08_paper.py from the results. Do not edit by hand.\n"
          + "".join(f"\\newcommand{{\\{n}}}{{{v}}}\n" for n, v, _, _ in numbers))

    # ---------------------------------------------------- bibliography
    refs = refs.sort_values("label", key=lambda s: s.str.lower(), kind="stable")
    bib = ["% Written by code/08_paper.py from data/external/references.csv. Do not edit by hand.",
           "\\begin{thebibliography}{99}"]
    for _, r in refs.iterrows():
        bib.append(f"\\bibitem[{r['label'].replace(' et al.', ' et~al.')}]{{{r['key']}}}")
        bib.append(r["entry"] + ".")
    bib += ["\\end{thebibliography}", ""]
    write(results / "08_references.tex", "\n".join(bib))

    # ---------------------------------------------------- report
    rep = Report(STEP, "Paper: numbers, tables and references")
    rep.text("The paper (`paper/paper.tex`) takes its numbers from "
             f"`{rel(results / '07_numbers.tex')}` and `{rel(tex)}`, its tables from "
             "`results/08_tab_*.tex`, its figures from `figures/07_*.pdf`, and its "
             "references from `data/external/references.csv`. Compile with "
             "`python run_all.py --latex`.")
    rep.heading("References, and how each was checked")
    not_full = refs[refs["verified"] != "yes"]
    if len(not_full):
        rep.text(f"**Not fully verified: {len(not_full)} of {len(refs)}.** "
                 + " ".join(f"`{k}`: {n}." for k, n in zip(not_full["key"], not_full["note"])))
    else:
        rep.text(f"All {len(refs)} references verified.")
    rep.table(["key", "verified", "checked against", "note"],
              [[r["key"], r["verified"], r["checked_against"], "" if pd.isna(r["note"]) else r["note"]]
               for _, r in refs.iterrows()])
    rep.text("'yes': authors, year, title, venue and volume/pages (and the DOI, when "
             "given) seen on the page in the second column. 'partly': some details "
             "could not be confirmed; they are left out of the entry or named in the note.")
    rep.heading("Numbers in the text, and where they come from")
    rep.table(["macro", "value", "from", "what"],
              [[f"`\\{n}`", v.replace("\\,", " "), f"`{s}`", w] for n, v, s, w in numbers])
    rep.text("Plus every number of step 07 (`checks/07_slides.md`).")
    rep.heading("Tables")
    rep.table(["file", "from", "what"], sources)
    rep.choices_in_effect(settings)
    rep.heading("What a person should check")
    rep.bullets([
        "References: open the 'checked against' links of the ones you will cite "
        "in your own work; decide about the ones marked 'partly'.",
        "The paper's claims stay within step 06's claims and their caveats.",
        "The numbers in the paper match the check reports of steps 03-06.",
    ])
    report = rep.write(variant)
    say(f"{len(numbers)} numbers, 5 tables, {len(refs)} references "
        f"({len(not_full)} not fully verified)")
    say(f"Report written: {rel(report)}")


if __name__ == "__main__":
    run(main)
