# Check report 00_setup_check: Setup check

Written by `code/00_setup_check.py`. Rerun with `python run_all.py --steps 00`.

Is this computer ready? Each row compares what we EXPECT with what we SEE on the machine that ran this script.

## Summary

| status | count |
|---|---|
| OK | 25 |
| WARNING | 0 |
| PROBLEM | 0 |

## Python

| item | expected | seen | status |
|---|---|---|---|
| Python version | 3.13 | 3.13 | OK |

## Packages (pinned in requirements.txt)

| item | expected | seen | status |
|---|---|---|---|
| entsoe-py | 1.0.0 | 1.0.0 | OK |
| highspy | 1.16.0 | 1.16.0 | OK |
| matplotlib | 3.11.2 | 3.11.2 | OK |
| numpy | 2.5.5 | 2.5.5 | OK |
| pandas | 3.1.1 | 3.1.1 | OK |
| pulp | 4.3.1 | 4.3.1 | OK |
| pyarrow | 26.0.1 | 26.0.1 | OK |
| pytest | 9.2.0 | 9.2.0 | OK |
| python-dotenv | 1.2.4 | 1.2.4 | OK |
| requests | 2.34.2 | 2.34.2 | OK |

## Project folders

| item | expected | seen | status |
|---|---|---|---|
| code/ | exists | exists | OK |
| tests/ | exists | exists | OK |
| data/raw/ | exists | exists | OK |
| data/processed/ | exists | exists | OK |
| checks/ | exists | exists | OK |
| results/ | exists | exists | OK |
| figures/ | exists | exists | OK |
| paper/ | exists | exists | OK |
| slides/ | exists | exists | OK |
| notes/ | exists | exists | OK |

## Secrets

| item | expected | seen | status |
|---|---|---|---|
| ENTSOE_API_KEY in .env | found | found (value not shown) | OK |
| FINGRID_API_KEY in .env | optional, not used yet | found (value not shown) | OK |
| .env listed in .gitignore | yes | yes | OK |
| .env.example holds a placeholder | yes | yes | OK |

## Choices in effect

| choice | value | default | first step | reason |
|---|---|---|---|---|
| bidding_zone | FI | FI | 02_process | The research question is about Finland; neighbours and DE (a higher-price benchmark) allow comparison. |
| sample_start | 2022-01-01 | 2022-01-01 | 02_process | Includes the 2022 price crisis; 2025-10-01 starts the 15-minute era. |
| sample_end | 2026-10-31 | 2026-10-31 | 02_process | Last full month before the project started; fixed so reruns agree. |
| planning_day | helsinki | helsinki | 02_process | A Finnish household thinks in local days; 'market' is the market's own day (00-24 Central European time, 01-01 Helsinki). |
| incomplete_days | drop | drop | 02_process | A day with missing prices cannot be planned as a whole; only DE's first days of 2015 and edge days are affected. |
| known_anomalies | keep | keep | 02_process | FI 2023-11-24 (-500, a trader's erroneous bid) was a real price that was paid; 'drop' shows how much one day matters. |
| price_resolution | native | native | 02_process | Keep prices as traded: hourly until 2025-09-30, 15 minutes after. |
| tariff | household | household | 04_tariff | A Finnish household pays fees, tax and VAT on what it buys; 'wholesale' (spot both ways) is the benchmark without them. |
| distribution_tariff | caruna_general | caruna_general | 04_tariff | Caruna is the largest distribution company; its fee lies between Oulu (low) and PKS (high). Night tariffs make charging cheaper. |
| buy_margin | 0.39 | 0.39 | 04_tariff | Retailer's spot margin in c/kWh excl. VAT: 0.39 is a low-cost offer (Vare 0.49 incl. VAT), 2.41 Helen's Market Price Electricity. |
| sell_margin | 0.30 | 0.30 | 04_tariff | Deducted from spot when selling, c/kWh: 0.2-0.6 is the usual range (2024 comparison); 0.30 is Helen's. |
| roundtrip_efficiency | 0.90 | 0.90 | 04_tariff | Share of the charged energy that comes back out; 90 % is a common figure for home lithium batteries including the inverter. |
| battery_kwh | 10 | 10 | 05_battery | A typical home battery size. |
| battery_kw | 5 | 5 | 05_battery | 5 kW with 10 kWh fills or empties in 2 hours, matching the 2-hour spread of step 03. |
| soc_start | empty | empty | 05_battery | Each planning day starts and ends at the same charge; empty is the simplest and keeps days independent. |
| forbid_simultaneous | yes | yes | 05_battery | A binary variable stops charging and discharging at once (MILP); 'no' is the plain LP, which can burn energy at negative prices. |
| wear_cost | 0 | 0 | 05_battery | EUR per kWh discharged; 0 because the break-even battery price already prices the battery. A wear cost only makes it trade less. |
| lifetime_years | 15 | 15 | 05_battery | Years the battery earns, for the break-even battery price. |
| discount_rate | 0.04 | 0.04 | 05_battery | Yearly rate to discount future earnings for the break-even price. |
| headline_from | 2023 | 2023 | 05_battery | The 2022 crisis year dominates averages; the headline uses the full years from 2023, with 2022 shown next to it. |

## What a person should check

- Every row says OK. A PROBLEM must be fixed before the next step.
- ENTSOE_API_KEY says WARNING when .env is missing. Steps that download data (run with --fetch) need it; other steps do not.
- Python and package versions match on every computer: if your report differs from the committed one, your environment differs.
- The key value never appears here, only whether it was found.
