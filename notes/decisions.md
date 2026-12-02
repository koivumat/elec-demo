# Decisions

Every decision, dated, with who decided and why. Analysis choices also live in
`code/choices.py`; this log says when and why they were set.

## 2026-11-23 (before and in step 00)

- **Workflow rules** as in AGENTS.md, from the teacher's project brief.
  (teacher)
- **Initial commit on main.** The repository was empty, so a pull request had
  nothing to merge into. The agent made one commit on `main` with a one-line
  README; everything else goes through PRs. This is the only direct commit to
  main. (agent, reported to teacher)
- **Fingrid key kept as an option.** `.env` may hold `FINGRID_API_KEY` as a
  second line in case we extend to Fingrid data later. Not used yet.
  (teacher)
- **LaTeX.** The teacher compiles with pdflatex when needed; the agent may
  compile and commit PDFs too. (teacher)
- **Sample period default: 2022-01-01 to 2026-10-31.** Includes the 2022 price
  crisis; the end is fixed so reruns give the same data. Registered as
  choices `sample_start`, `sample_end`. (agent proposed, teacher agreed)
- **Price resolution is a choice.** Day-ahead prices are hourly until
  2025-09-30 and 15-minute from delivery day 2025-10-01. Default `native`
  keeps both; alternatives `hourly` and `15min`. Registered as
  `price_resolution`. (agent)
- **Bidding zone is a choice**, default FI; SE1 and EE allow comparisons.
  Registered as `bidding_zone`. (agent)
- **Tariff step added** (step 04) because buying and selling prices differ a
  lot for a Finnish household. (agent proposed, teacher agreed)
- **LP or MILP** will be a choice in step 05: a pure LP can charge and
  discharge at once when prices are negative; a binary variable prevents it.
  (agent proposed)
- **One standard loop for every step**, with a block for committing verified
  outputs from the teacher's run (downloaded data, reports that depend on the
  teacher's machine). Merge with "Create a merge commit". (agent)
- **Line endings.** `.gitattributes` stores text with LF, and scripts write
  `\n`, so reports from Windows and Linux are identical. (agent)
- **Pinned packages** (requirements.txt) chosen as the current versions that
  work with Python 3.13 on 2026-11-23. The modelling library is added in
  step 05. (agent)

## 2026-11-25 (step 01)

- **Fetch everything, choose later.** Step 01 downloads all three zones (FI,
  SE1, EE) for every year from 2015-01-01 to 2026-10-31 and reads no
  choices. The choices `bidding_zone`, `sample_start`, `sample_end` now start
  in step 02. Raw data is the same for every variant; forks start at
  processing. (agent proposed, teacher agreed)
- **Start in 2015** (about 22 MB of CSV in total, no file above 2 MB).
  (teacher)
- **No raw XML kept.** The CSV is what the standard client (entsoe-py)
  returns; the check report lists what the client changes. (teacher)
- **One CSV per zone and calendar year (Helsinki time)** with columns
  `time_utc, time_helsinki, price_eur_mwh, minutes`. UTC is the key;
  Helsinki time is for reading. (agent)
- **Retries and rate limits** (teacher asked for robust handling): our own
  retry layer, the client's own retries switched off; 120 s time-out per
  request; 2 s between requests; network errors, time-outs and HTTP 5xx
  retried after 10, 30, 60, 120, 300 s; HTTP 429 waits 660 s (ENTSO-E bans
  for about 10 minutes after 400 requests per minute per token); other errors
  (401 wrong key, 400) fail at once. A failed file does not stop the others;
  the run ends with exit code 1 and the command can simply be run again.
  Files are written to a temporary name and renamed, so no half-written file
  is ever left. (agent)
- **Existing files are not downloaded again** (teacher). A run downloads
  only the files missing from `data/raw/`; to refresh a file (for example
  after ENTSO-E corrects data), delete it and run again. The key is needed
  only when something is missing. The report does not say which files were
  downloaded in this run (the terminal does), so it changes only when the
  data changes. This replaces the earlier plan to download everything on
  every run. (teacher asked, agent implemented)
- **SE3 and DE added** (teacher), as `bidding_zone` alternatives too. SE3
  is the Stockholm area; DE is a higher-price benchmark. Total download now
  60 files, about 37 MB, no file above 2 MB. (teacher)
- **DE joins two ENTSO-E zones.** Germany was DE-AT-LU until delivery day
  2018-09-30 and DE-LU from 2018-10-01 (Austria split off). Our "DE" uses
  DE-AT-LU before 2018-10-01 00:00 Berlin time and DE-LU from then on, so the
  series covers 2015 onwards. The 2018 file needs two requests; the check
  report shows the rows around the join. (agent)
- **Steps that read no choices run once per run_all call**, not once per
  variant in a sweep (`uses_choices=False` in run_all.py). (agent)

## 2026-11-26 (steps 02 and 03)

- **Steps 02 and 03 in one branch and PR** (`step-02-03-process-describe`),
  because the figures of 03 help to verify 02. Tag after merging:
  `verified-02-03-process-describe`. (teacher)
- **New choice `planning_day`**, default `helsinki` (00-24 Helsinki time),
  alternative `market` (the market's own day, 00-24 Central European time =
  01-01 Helsinki). Used for days in steps 02-03 and later as the battery's
  planning day. With `market`, the last day of the sample is incomplete
  (the raw data ends at midnight Helsinki time) and is dropped. (agent)
- **New choice `incomplete_days`**, default `drop` (a day with a missing
  price cannot be planned as a whole), alternative `keep`. With the data we
  have, only DE before 2015-01-06 and the market-day edge are affected. No
  filling of gaps: there are almost none. (agent)
- **New choice `known_anomalies`**, default `keep`, alternative `drop`.
  The only listed anomaly is FI 2023-11-24 (prices down to -500 after a
  trader's erroneous bid; EE and SE1 were not affected). Keep by default:
  the prices were real and were paid. (agent)
- **`price_resolution`**: `hourly` averages each hour's four quarter-hours;
  `15min` repeats each hourly price four times. Both keep every day's
  time-weighted mean price (checked in the report and in tests). (agent)
- **Processed data**: one Parquet file `data/processed/prices.parquet` for
  the chosen zone, columns `time_utc` (UTC), `day` (planning day, Parquet
  date), `price_eur_mwh`, `minutes`. (agent)
- **Daily spread** as the key statistic in step 03: mean of the most
  expensive h hours minus mean of the cheapest h hours of a day, intervals
  weighted by length, h = 1, 2, 4 (all three shown, so no choice needed).
  **Upper bound**: sum of daily spreads / 1000 = EUR per kWh of storage per
  year for one cycle a day without losses. (agent)
- **All means are time-weighted** (an hour counts as four quarter-hours).
  Fixed in step 01's report, where the plain mean of rows was used. (agent)
- **Figures**: zones keep fixed colours; years use an ordinal blue ramp
  (light = early), checked with a colour validator; legends sit outside the
  plot area. (agent)
- **Zone comparison** (teacher asked for summary figures across regions).
  Step 02 processes every zone with the same choices and writes
  `data/processed/prices_all_zones.parquet` (column `zone` added) next to
  the chosen zone's `prices.parquet`, which is unchanged. Step 03 adds a
  table (mean price, daily spread, negative hours, upper bound, share of
  time with the same price as the chosen zone) and three figures
  (`03_zones_yearly.svg`, `03_zones_hour_profile.svg`,
  `03_zones_spread.svg`). Processing stays in step 02 only. (teacher asked,
  agent designed)
- **Zone colours live in `common.ZONE_COLORS`**, shared by all figures.
  (agent)

## 2026-11-30 (fix-external-benchmarks)

- **External benchmarks in the step 03 report** (teacher asked). Published
  yearly mean prices and negative hours, entered by hand in
  `data/external/benchmarks.csv` (value as published, unit, converted
  value, conversion, source, link, date accessed); step 03 computes ours the
  same way (time-weighted, each zone's own calendar year) and shows both,
  with the difference. Links and lessons in `notes/sources.md`. (teacher
  asked, agent designed)
- **Swedish figures converted** from öre/kWh incl. 25 % VAT with the ECB
  2024 average 11.4325 SEK/EUR (via Suomen Pankki). (agent)
- **FI negative hours from an unlabelled chart** are kept only because a
  figure stated in words (900 negative or zero hours in 2024) confirms the
  reading independently; matching our own numbers alone would be circular.
  (agent)
- **FI 2025 from euenergy.live kept, marked unexplained** (40.7 vs our
  40.47; no definition of ours gives 40.7; the source does not document its
  method). A teaching example of a secondary source disagreeing. (agent)

## 2026-11-30 (workflow change)

- **The agent does the git work; the teacher reviews and approves.** The
  teacher's computer needs git set up, so from now on the agent runs the
  tests and `run_all.py`, commits code and outputs, pushes, opens the PR,
  and, **only after the teacher's explicit approval in the chat for that
  PR**, merges (merge commit), deletes the branch and tags. The teacher
  reviews in GitHub's "Files changed" tab; local runs are optional (ZIP
  download, no git needed). Steps that need new downloads: the teacher runs
  `--fetch` in a ZIP copy and attaches the new files to the chat. Written
  down in AGENTS.md and notes/dev-loop.md. (teacher)
- What stays the same: one branch and one PR per step, check reports with
  EXPECT and SEE, nothing reaches `main` without the teacher's approval.
  What is lost for now: the teacher's independent rerun on another computer
  (steps 02-03 showed byte-identical outputs on both machines). (agent)
- **Correction, same day:** the agent's proxy refuses deleting branches and
  creating tags (HTTP 403 via the GitHub API and via git; found when
  cleaning up after PR #4). The agent merges approved PRs; the teacher
  deletes the branch and tags on GitHub (buttons, no git needed). The
  branch `fix-external-benchmarks` was left for the teacher to delete.
  (agent, reported to teacher)

## 2026-11-30 (steps 04 and 05)

- **Pure grid arbitrage** (teacher): the battery only buys from and sells to
  the grid; no household load.
- **Steps 04 and 05 in one branch and PR** (`step-04-05-tariff-battery`,
  tag `verified-04-05-tariff-battery`). (teacher)
- **Modelling: PuLP + HiGHS** (agent proposed, teacher agreed). PuLP 4.3.1
  has a new API (variables via `problem.add_variable(...)`, `solve()` returns
  statistics with `.status`); written down in `code/battery_tools.py`.
  HiGHS prints a banner on first use; hidden at file-descriptor level.
- **One MILP per planning day**, with a binary so the battery does not charge
  and discharge at once; the plain LP is choice `forbid_simultaneous=no`.
  Day-ahead prices are known the day before, so planning each day with its
  own prices is realistic. Days where no trade can pay (best sale after
  losses and wear below the cheapest purchase) skip the solver: doing
  nothing is provably optimal there. (agent)
- **Tariff formula**: buy = (spot + buy margin + distribution fee +
  electricity tax) x (1 + VAT); sell = spot - sell margin - feed-in fee.
  Legal rates by date in `data/external/tariff_law.csv` (VAT 24 %, 10 %
  2022-12-01..2023-04-30, 25.5 % from 2024-09-01; tax 2.253 c/kWh, 2.325
  from 2026-04-01); distribution tariffs in
  `data/external/distribution_tariffs.csv`. Simplification: today's
  distribution fee and margins for every year; fixed monthly fees left out
  (paid with or without a battery). (agent)
- **New choices** (defaults agreed by the teacher): tariff (household),
  distribution_tariff (caruna_general: the largest distribution company,
  between Oulu and PKS), buy_margin 0.39 c/kWh excl. VAT (low-cost offer),
  sell_margin 0.30 c/kWh, roundtrip_efficiency 0.90, battery 10 kWh / 5 kW,
  soc_start empty, forbid_simultaneous yes, wear_cost 0, lifetime 15 years,
  discount rate 4 %, headline_from 2023. (agent proposed, teacher agreed)
- **Answer as a break-even battery price** (EUR per kWh at which discounted
  earnings pay for the battery), so no battery price has to be assumed.
  (agent proposed, teacher agreed)
- **Step 05 compares all three tariffs** in its report, whatever the chosen
  tariff, because the gap between them is the main finding. (agent)
- **Household tariffs need dates from 2021 on** (the law table starts
  there); a run with an earlier sample and tariff=household stops with a
  clear message. (agent)

## 2026-12-02 (step 06)

- **Robustness design** (agent; teacher asked for the sweep and for the
  agent's reading of what the results mean). Around the current choices:
  every alternative of every battery, tariff and modelling choice, one at a
  time; a most and a least favourable household case (all favourable or
  unfavourable tariff and battery choices at once); wholesale arbitrage in
  every zone with wear cost 0 and 0.02; lifetime, discount rate and headline
  years only change the arithmetic, so they reuse the current run. Not
  swept: bidding_zone under household fees (Finnish fees), sample
  start/end (the headline years decide), incomplete_days (none in FI).
- **In memory and in parallel.** Step 06 calls the same functions as steps
  02, 04 and 05 (helpers moved from 05_battery.py to battery_tools.py; step
  05's outputs unchanged, checked byte for byte) and writes no variant
  folders. About 35 runs; several minutes.
- **Installed battery prices for comparison** in
  `data/external/battery_prices.csv`: Elisa 28 kWh about 500 EUR/kWh and
  14 kWh about 621 EUR/kWh (incl. the lowest installation price), the
  Turku study's system 667 EUR/kWh, EUPD's European average 711 EUR/kWh.
  The cheapest is the bar a claim must clear.
- **Claims with computed verdicts.** Each claim's verdict comes from the
  numbers ('supported, narrowly' when the margin is under 25 %), so it
  changes if the data or choices do; the wording is the agent's proposal for
  the teacher to judge. Written down as a rule in AGENTS.md.
- **The −500 day measured directly.** Dropping 2023-11-24 makes 2023 an
  incomplete year, which silently removes 2023 from the headline average;
  the claim therefore uses what the battery earned on that day itself. The
  report says so next to the table. (agent, found while checking the
  report)

## 2026-12-02 (step 07, slides)

- **Slides first, the paper as a separate step 08** (teacher: "first
  slides"). Branch `step-07-slides`. (teacher asked, agent named)
- **Minimal wording** (teacher): one message per slide in the title, a
  figure, and one small grey line of detail; the speaker carries the rest.
  (teacher)
- **Nothing typed by hand.** `code/07_slides.py` writes every number on the
  slides as a LaTeX macro (`results/07_numbers.tex`) and redraws the figures
  as slide-sized PDFs (`figures/07_*.pdf`; pdflatex cannot include SVG). The
  check report lists each number with the file and column it comes from. A
  test checks that every macro the slides use is defined. (agent)
- **Robustness slide** leaves out scenarios averaged over other years
  (known_anomalies=drop), as flagged in step 06. The slide's "best case"
  (222 EUR/kWh) includes 2022; the plot shows the headline years; the slide
  says so. (agent, found while checking)
- **Slide style**: Beamer, plain look, the project's colours. (agent)

## 2026-12-02 (step 08, paper)

- **Paper content** (teacher: "include your view of what is important;
  brief, basic, good academic style"). Sections: introduction, related work,
  data, household prices, model, results, robustness, discussion,
  conclusion, appendix on reproducibility. The discussion states the agent's
  three findings (price gap binds; rare days; prices and tariffs beat
  modelling detail) and the limits (own use, reserves, history only).
  (teacher asked, agent wrote)
- **Nothing typed by hand, again.** `code/08_paper.py` writes the extra
  numbers (`results/08_numbers.tex`), the five tables (`results/08_tab_*.tex`)
  and the bibliography (`results/08_references.tex`); the paper reuses the
  step 07 figures. Tests check that every macro is defined and that every
  citation has a reference and every reference is cited. (agent)
- **References checked and flagged** (teacher). `data/external/references.csv`
  records for each reference whether it was verified, against which page,
  and what was not. Details that could not be confirmed (two DOIs, issue and
  page numbers) are left out rather than filled in from memory. Found while
  checking: the Karttunen et al. paper has 7 authors, not the 2 named in the
  press release; PuLP's first author is Dunning. (agent)
- **Corrections found by reading the compiled paper.** Wrong reason for the
  two benchmark mismatches (only SE1 is published incl. VAT); "all 41
  variations" was wrong (24 household variations); the claim that tax
  matters more than the battery price was too strong (without the tax the
  break-even is still far below the battery price). (agent, found while
  checking)
- **Watermark** (teacher): every page of the paper carries a large grey
  diagonal "AI-GENERATED DEMO / NOT VERIFIED -- DO NOT TRUST OR CITE"
  behind the text (eso-pic, sized to the page). (teacher)
