# Project status

Read this first in every session. If it disagrees with git, git wins.

Last updated: step 08 paper (branch `step-08-paper`, PR open, waiting for
the teacher's approval). Steps 00-07 verified (06 and 07 merged by the
teacher; not tagged yet).

Workflow since 2026-11-30: the agent runs, commits, pushes and, after the
teacher's approval in the chat, merges; the teacher deletes the branch and
tags on GitHub (see notes/dev-loop.md).

## Steps

| step | branch | what | status |
|---|---|---|---|
| 00 | step-00-skeleton | folders, rules, notes, run_all.py, choices, setup check, tests, LaTeX stubs | verified (`verified-00-skeleton`) |
| 01 | step-01-fetch | download FI, SE1, SE3, EE, DE day-ahead prices 2015-01-01..2026-10-31 from ENTSO-E to data/raw (CSV); needs `--fetch` | verified (`verified-01-fetch`) |
| 02 | step-02-03-process-describe | pick zone, sample, planning day; incomplete days; anomalies; resolution; Parquet | verified (`verified-02-03-process-describe`) |
| 03 | step-02-03-process-describe | yearly prices, daily spreads, upper bound of battery earnings, hour profile; comparison of all zones; figures | verified (`verified-02-03-process-describe`); published benchmarks added by fix-external-benchmarks (PR #4, merged) |
| 04 | step-04-05-tariff-battery | household buy and sell prices: VAT, electricity tax, distribution fee, margins (sources in data/external) | verified (`verified-04-05-tariff-battery`) |
| 05 | step-04-05-tariff-battery | one-day battery MILP (PuLP + HiGHS) over every day; tariffs compared; break-even battery price | verified (`verified-04-05-tariff-battery`) |
| 06 | step-06-robustness | sweep every choice, combined bounds, zones; claims with computed verdicts | verified (PR #7, merged; tag later) |
| 07 | step-07-slides | Beamer slides: figures and numbers written by code/07_slides.py | verified (PR #8, merged) |
| 08 | step-08-paper | the paper (LaTeX): numbers, tables and references written by code/08_paper.py | PR open |

Step 04 (tariff) was added to the original plan: the gap between buying and
selling prices likely matters more for the answer than the optimiser.
Steps 02 and 03 share one branch and PR (teacher's request: the figures of
03 help to verify 02).

## Findings from the teacher's checks

- Step 00: setup check on the teacher's computer 23 OK, 0 warnings, 0
  problems; both API keys found.
- Step 01, teacher's first run: `DE 2018: FAILED: Both dates must have the
  same UTC offset` (a request mixed Helsinki and Berlin time). Fixed; tests
  now also run the real entsoe-py client on fake XML.
- Step 01, verified data: 60 files, 59 complete. DE 2015 lacks 97 hours:
  ENTSO-E's DE-AT-LU data starts 2015-01-05 00:00 Berlin time. All facts in
  the report matched (FI highest yearly mean 2022; FI 2023-11-24 nine hours
  at -500, only FI affected; DE highest month 2022-08; SE3 above SE1 since
  2020).
- Step 01 report bug, found while building step 03 and fixed in the step
  02-03 PR: the per-file "mean" was a plain mean of rows, so in 2025 a
  quarter-hour counted as much as an hour (FI 2025: 42.09 instead of the
  time-weighted 40.47). Only 2025 means changed (and SE1 2015 by 0.01 from
  rounding); the data did not.
- Steps 02-03, agent's run on the committed data (to be confirmed by the
  teacher): FI 2022-01-01..2026-10-31 has 1765 days, all complete. Upper
  bound for a 2-hour battery (one cycle a day, no losses, spot prices):
  69 EUR/kWh in 2022, 23-29 EUR/kWh a year in 2023-2025.
- Steps 02-03, teacher's run: every output reproduced byte for byte on the
  teacher's computer (only the setup report differed: it lacked the three
  new choices, because the agent had restored main's copy instead of
  regenerating it).
- Zone comparison added at the teacher's request (same branch): step 02 also
  writes `prices_all_zones.parquet` (all zones, same choices), step 03
  compares them. Over 2022-2026: mean price SE1 36, SE3 67, FI 71, EE 107,
  DE 123 EUR/MWh; mean daily 2-hour spread SE1 38, SE3 89, FI 98, DE 129,
  EE 154. EE, not DE, is the high benchmark for a battery. FI has the same
  price as SE3 40 %, EE 39 %, SE1 33 % and DE 5 % of the time.
- External benchmarks (fix-external-benchmarks): 13 of 16 published
  figures match ours to 0.01 (DE regulator: exact for 2023-2025). Explained
  exceptions: SE1/SE3 (published in öre incl. VAT), DE 2025 negative hours
  (574.75 vs 573: counting of quarter-hours), FI 2025 from a secondary
  source (40.7 vs 40.47, unexplained).
- Steps 04-05, agent's run (to be reviewed by the teacher): pure grid
  arbitrage with a 10 kWh / 5 kW battery, FI, full years 2023-2025:
  household tariff 59 EUR a year (break-even battery price 66 EUR/kWh),
  without electricity tax 91 EUR (102 EUR/kWh), wholesale 295 EUR
  (327 EUR/kWh). With 2022: 117 / 162 / 403 EUR. Buying costs about 90
  EUR/MWh more than selling pays (Caruna general tariff), so on about three
  days in four no trade can pay; 84 % of household earnings come from the
  best 10 % of days. Checked alternatives: Caruna night tariff 80 EUR a
  year; wear cost 0.02 EUR/kWh cuts wholesale from 295 to 205 EUR and
  cycling by more than half.
- Step 06, agent's run (to be reviewed by the teacher): 36 scenarios.
  Household break-even battery price at most 222 EUR/kWh (most favourable
  combination, 2022 included), against about 500 EUR/kWh for the cheapest
  installed home battery found: the main claim holds in every scenario.
  Wholesale in FI: 327 EUR/kWh (448 with 2022), narrowly below 500. EE
  wholesale: 683 (536 with wear 0.02), above 500. Fees and taxes take 80 %
  of the earnings. Modelling details move the answer by at most 9 %; the
  tariff, wear cost, distribution fee and buy margin matter most.
- Step 07: 14 slides, minimal wording (teacher's request: room to present
  verbally): question, data, daily swings, household buy/sell gap, the
  model, the best day, the answer, earnings by year, concentration,
  robustness, zones, claims, how it was built.
- Step 08, agent's draft (to be reviewed by the teacher): 7-page paper.
  The agent's view of what matters: (1) the household buy/sell gap binds,
  not the size of price swings; (2) earnings come from a few rare days;
  (3) prices and tariffs move the answer far more than modelling detail.
  19 references; 4 not fully verified (gelman2014 authors, schmidt2019
  issue/pages, steegen2016 initials/DOI/pages, eupd2026 secondary source);
  DOIs of walawalkar2007 and sioshansi2009 left out (not confirmed).

## Open questions

- Claims in the paper (step 08): the teacher judges the agent's wording,
  in particular the Discussion section.
- The 4 references flagged in checks/08_paper.md: confirm the missing
  details from a library copy, or keep them as they are.
- Grid-scale battery prices (for the wholesale claim) and a check of the
  Elisa price list close to publication; retail battery prices fall fast.
- Distribution fees and margins are today's, applied to all years. Is that
  good enough, or should older price lists be added?
- Possible extensions: frequency reserves (FCR-D) with Fingrid data;
  behind-the-meter use with a household load profile.
