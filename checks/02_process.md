# Check report 02_process: Process prices

Written by `code/02_process.py`. Rerun with `python run_all.py --steps 02`.

From the raw files of zone **FI** to one price series in `data/processed/prices.parquet`, for the planning days 2022-01-01 to 2026-10-31.

## Rows at each stage

| stage | rows | hours of prices |
|---|---|---|
| raw files (12: prices_FI_2015.csv .. prices_FI_2026.csv) | 132240 | 103728 |
| days 2022-01-01 to 2026-10-31 (helsinki days) | 70872 | 42360 |
| known anomalies: keep | 70872 | 42360 |
| incomplete days: drop | 70872 | 42360 |
| resolution: native | 70872 | 42360 |

EXPECT: the hours of prices do not change in the last stage; only the number of rows can (one hour = 1 or 4 rows).

## Days

| what | days |
|---|---|
| days in the sample | 1765 |
| complete | 1765 |
| incomplete | 0 |
| dropped as known anomalies | 0 |
| days in the output | 1765 |

No incomplete days.

EXPECT for the default (FI, 2022-01-01 to 2026-10-31, Helsinki days): 1765 days, all complete. With planning_day=market the last day is incomplete, because the raw data ends at midnight Helsinki time, an hour before the market day ends.

## Rows per day

| rows in a day | number of days |
|---|---|
| 23 | 4 |
| 24 | 1362 |
| 25 | 3 |
| 92 | 1 |
| 93 | 1 |
| 96 | 392 |
| 100 | 2 |

EXPECT, native resolution with Helsinki days: 24 rows on ordinary days before the switch and 96 after; 23 and 25 on daylight saving days (92 and 100 after the switch); 93 on 2025-10-01 (one hour, then 92 quarter-hours). Hourly: 23, 24, 25 only. 15min: 92, 96, 100 only.

## Does the resolution change keep the prices?

| check | before | after |
|---|---|---|
| time-weighted mean price (EUR/MWh) | 71.2476 | 71.2476 |
| largest change in a day's mean price |  | 0.000000 |

EXPECT: the same mean before and after, and 0 change in every day.

## The output file: `data/processed/prices.parquet`

| column | type | meaning |
|---|---|---|
| time_utc | datetime64[us, UTC] | start of the interval (UTC; convert to Helsinki for reading) |
| day | object (Parquet date) | planning day (helsinki) |
| price_eur_mwh | float64 | day-ahead price, EUR/MWh |
| minutes | int16 | length of the interval: 60 or 15 |

70872 rows. Read back from disk and compared with what was written: identical.

First and last rows:

| time_utc | Helsinki time | day | price_eur_mwh | minutes |
|---|---|---|---|---|
| 2021-12-31T22:00:00Z | 2022-01-01 00:00 | 2022-01-01 | 29.76 | 60 |
| 2021-12-31T23:00:00Z | 2022-01-01 01:00 | 2022-01-01 | 46.60 | 60 |
| 2022-01-01T00:00:00Z | 2022-01-01 02:00 | 2022-01-01 | 41.33 | 60 |
| 2026-10-31T21:15:00Z | 2026-10-31 23:15 | 2026-10-31 | 24.26 | 15 |
| 2026-10-31T21:30:00Z | 2026-10-31 23:30 | 2026-10-31 | 22.67 | 15 |
| 2026-10-31T21:45:00Z | 2026-10-31 23:45 | 2026-10-31 | 21.23 | 15 |

## All zones, for comparisons: `data/processed/prices_all_zones.parquet`

Every zone went through exactly the same steps and choices as FI above. Columns as above, plus `zone` (category).

| zone | rows | days | incomplete days | dropped anomaly days | time-weighted mean |
|---|---|---|---|---|---|
| FI | 70872 | 1765 | 0 | 0 | 71.25 |
| SE1 | 70872 | 1765 | 0 | 0 | 36.48 |
| SE3 | 70872 | 1765 | 0 | 0 | 66.63 |
| EE | 70872 | 1765 | 0 | 0 | 107.21 |
| DE | 70872 | 1765 | 0 | 0 | 122.75 |

354360 rows. The FI rows equal `data/processed/prices.parquet`: yes. EXPECT for the default: 1765 days in every zone.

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

- Rows at each stage: nothing disappears that you did not ask for.
- Days: the number of days is right for the sample period, and any dropped day makes sense.
- Rows per day: only the counts listed under EXPECT appear.
- The resolution change keeps every day's mean price.
- The output file has the four columns, and the first and last rows are the first and last hours you expect.
