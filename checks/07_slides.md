# Check report 07_slides: Slides: figures and numbers

Written by `code/07_slides.py`. Rerun with `python run_all.py --steps 07`.

Every number on the slides comes from a macro in `results/07_numbers.tex`, written here from the results. Compile the slides with `python run_all.py --latex`; the compiled `slides/slides.pdf` is committed.

## Numbers on the slides, and where they come from

| macro | value | from | what |
|---|---|---|---|
| `\NDays` | 1765 | `data/processed/prices.parquet` | days |
| `\FirstDay` | 1 Jan 2022 | `data/processed/prices.parquet` | first day |
| `\LastDay` | 31 Oct 2026 | `data/processed/prices.parquet` | last day |
| `\NZones` | 5 | `data/processed/prices_all_zones.parquet` | zones |
| `\HeadYears` | 2023--2025 | `results/06_scenarios.csv` | years |
| `\SpreadTwo` | 75 | `results/03_yearly.csv` | mean_spread_2h, headline years |
| `\Gap` | 90 | `tariff_tools.household_prices` | buy - sell at spot 0, last day |
| `\HouseEUR` | 59 | `results/05_headline.csv` | household |
| `\HouseBE` | 66 | `results/05_headline.csv` | household |
| `\NoTaxEUR` | 91 | `results/05_headline.csv` | household_no_tax |
| `\NoTaxBE` | 102 | `results/05_headline.csv` | household_no_tax |
| `\WholeEUR` | 295 | `results/05_headline.csv` | wholesale |
| `\WholeBE` | 327 | `results/05_headline.csv` | wholesale |
| `\HouseEURtwo` | 117 | `results/05_headline.csv` | household, from 2022 |
| `\FeeShare` | 80 | `results/05_headline.csv` | 1 - household / wholesale |
| `\PriceLow` | 500 | `data/external/battery_prices.csv` | cheapest |
| `\PriceHigh` | 711 | `data/external/battery_prices.csv` | dearest |
| `\NScen` | 41 | `results/06_scenarios.csv` | rows |
| `\MaxHouseBE` | 222 | `results/06_scenarios.csv` | household scenarios, max incl. 2022 |
| `\ShortBy` | 2.3 | `battery_prices.csv / 06_scenarios.csv` | cheapest battery / best household break-even |
| `\TopShare` | 83 | `results/06_scenarios.csv` | top10_share, as chosen now |
| `\TradedShare` | 26 | `results/06_scenarios.csv` | days_traded_share |
| `\TopZone` | EE | `results/06_scenarios.csv` | zone with highest wholesale break-even |
| `\TopZoneBE` | 683 | `results/06_scenarios.csv` | its break-even |
| `\BestDay` | 5 January 2024 | `results/05_daily.csv` | day with highest profit |
| `\BestDayEUR` | 16 | `battery_tools.solve_day` | profit on that day |
| `\BatKWh` | 10 | `choices` | battery_kwh |
| `\BatKW` | 5 | `choices` | battery_kw |
| `\RoundTrip` | 90 | `choices` | roundtrip_efficiency |
| `\Life` | 15 | `choices` | lifetime_years |
| `\Rate` | 4 | `choices` | discount_rate |

## Figures

| file | shows |
|---|---|
| 07_zone_prices.pdf | monthly mean price per zone |
| 07_hour_profile.pdf | FI mean price by hour of day, per year |
| 07_example_day.pdf | spot, buy and sell prices on the typical day 2025-12-01 |
| 07_best_day.pdf | prices and stored energy on the best day 2024-01-05 |
| 07_yearly_earnings.pdf | earnings per year for the three tariffs |
| 07_concentration.pdf | cumulative share of earnings, best days first |
| 07_robustness.pdf | range of the break-even price when each choice changes |
| 07_zones.pdf | wholesale break-even per zone |

The same figures as in the check reports of steps 01-06, redrawn at slide size; the numbers behind them are the same files.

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

- The numbers above match the check reports of steps 03-06.
- In `slides/slides.pdf`: every slide is readable from the back of a room, and nothing is said that the check reports do not support.
