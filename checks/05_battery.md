# Check report 05_battery: Battery earnings

Written by `code/05_battery.py`. Rerun with `python run_all.py --steps 05`.

Zone **FI**, tariff **household**. A 10 kWh battery with 5 kW, round trip 90%, empty at the start and end of every planning day, wear cost 0 EUR/kWh, MILP (no charging and discharging at once). Every day is planned with that day's prices, which are known the day before.

The model (see `code/battery_tools.py`): maximise sum(sell x discharge - buy x charge) over the day, with the stored energy following charging and discharging (with losses), within the battery's size and power. Days where no trade can pay (best sale after losses below the cheapest purchase) are not sent to the solver: doing nothing is optimal there.

## The answer

| tariff | full years | EUR a year | break-even EUR/kWh | EUR a year incl. 2022 | break-even incl. 2022 |
|---|---|---|---|---|---|
| household | 2023 2024 2025 | 59.12 | 66 | 117.04 | 130 |
| household_no_tax | 2023 2024 2025 | 91.49 | 102 | 161.57 | 180 |
| wholesale | 2023 2024 2025 | 294.54 | 327 | 402.76 | 448 |

Break-even battery price: the price per kWh of storage at which the yearly earnings, over 15 years and discounted at 4%, just pay for the battery (annuity factor 11.12). A battery costing more per kWh does not pay off from arbitrage alone. Compare it with what home batteries cost installed.

EXPECT: household earnings a small fraction of wholesale ones (step 04: buying costs about 90 EUR/MWh more than selling pays); without the electricity tax a little more; wholesale earnings below step 03's upper bound unless the battery often cycles more than once a day.

Note on wear: with wear cost 0 EUR/kWh, cycling costs nothing in the model, so the battery cycles whenever the price gap beats the losses, under wholesale prices often twice a day or more (see 'full cycles' below). Real batteries wear with every cycle; wear_cost=0.02 or 0.05 shows how much that changes the answer.

## Per year

**household** (the chosen tariff)

| year | days | days traded | EUR | MWh fed into the grid | full cycles |
|---|---|---|---|---|---|
| 2022 | 365 | 256 | 290.81 | 2.346 | 234.6 |
| 2023 | 365 | 85 | 43.91 | 0.716 | 71.6 |
| 2024 | 366 | 81 | 74.17 | 0.747 | 74.7 |
| 2025 | 365 | 114 | 59.29 | 1.009 | 100.9 |
| 2026* | 304 | 80 | 27.40 | 0.517 | 51.7 |

**household_no_tax**

| year | days | days traded | EUR | MWh fed into the grid | full cycles |
|---|---|---|---|---|---|
| 2022 | 365 | 298 | 371.82 | 2.876 | 287.6 |
| 2023 | 365 | 135 | 73.23 | 1.258 | 125.8 |
| 2024 | 366 | 117 | 102.00 | 1.094 | 109.4 |
| 2025 | 365 | 171 | 99.24 | 1.583 | 158.3 |
| 2026* | 304 | 137 | 51.62 | 1.051 | 105.1 |

**wholesale**

| year | days | days traded | EUR | MWh fed into the grid | full cycles |
|---|---|---|---|---|---|
| 2022 | 365 | 365 | 727.43 | 6.737 | 673.7 |
| 2023 | 365 | 365 | 260.63 | 6.332 | 633.2 |
| 2024 | 366 | 365 | 300.91 | 6.722 | 672.2 |
| 2025 | 365 | 365 | 322.07 | 7.803 | 780.3 |
| 2026* | 304 | 304 | 273.35 | 9.031 | 903.1 |

\* part of a year. Full cycles: energy fed into the grid divided by the battery size.

Step 03's upper bound for a 2-hour battery of this size (one cycle a day, no losses, spot prices): 2022: 689.12 EUR; 2023: 256.80 EUR; 2024: 273.28 EUR; 2025: 291.16 EUR; 2026: 226.57 EUR. Compare with the wholesale row.

![05_yearly_profit.svg](../figures/05_yearly_profit.svg)

## A few days earn most of it

| tariff | days from 2023 | days traded | share of earnings from the best 10 % of days |
|---|---|---|---|
| household | 1400 | 360 | 84 % |
| household_no_tax | 1400 | 560 | 67 % |
| wholesale | 1400 | 1399 | 34 % |

![05_profit_concentration.svg](../figures/05_profit_concentration.svg)

EXPECT: with household prices, most days earn nothing and a handful of price-spike days earn almost everything; wholesale earnings are spread more evenly.

## Two example days

Typical day 2025-12-01 (household): earned 0.0000 EUR, took 0.00 kWh from the grid, fed in 0.00 kWh.

Best day 2024-01-05 (household): earned 16.0558 EUR, took 16.10 kWh from the grid, fed in 14.49 kWh.

![05_example_days.svg](../figures/05_example_days.svg)

EXPECT: on the typical day the battery stays empty (no trade pays); on the best day it charges when buying is cheapest and empties into the highest selling prices.

## Checks a machine can do, shown for a person

| tariff | days solved | lowest day's profit | energy balance error | stored energy outside 0..E | power over limit | intervals charging and discharging at once |
|---|---|---|---|---|---|---|
| household | 669 | 0.000000 | 1.1e-14 | 0.0e+00 | 5.3e-15 | 0 |
| household_no_tax | 919 | 0.000000 | 1.1e-14 | 1.1e-14 | 1.8e-15 | 0 |
| wholesale | 1765 | 0.000000 | 7.0e-13 | 6.1e-13 | 1.3e-14 | 0 |

EXPECT: lowest day's profit 0 or more (doing nothing is always allowed); errors about 1e-9 or smaller; no interval charging and discharging at once when forbid_simultaneous=yes.

**MILP or LP?** On days with a negative buy price, the other model (LP) for comparison:

| tariff | days with a negative buy price | earnings (MILP, used) | earnings (LP) |
|---|---|---|---|
| household | 2 | 5.05 | 6.94 |
| household_no_tax | 3 | 6.08 | 8.59 |
| wholesale | 267 | 93.48 | 95.33 |

EXPECT: the LP earns more on those days by charging and discharging at once, burning energy that it is paid to take; with household prices a negative buy price is rare (fees and tax come on top of spot).

## Outputs

- `results/05_daily.csv`: one row per day (household)
- `results/05_yearly.csv`: per year and tariff
- `results/05_headline.csv`: the answer table above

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

- The answer: the order of magnitude; household against wholesale.
- Per year: the days add up; full cycles are plausible (at most a few hundred a year).
- The example days: the battery does what EXPECT says.
- The machine checks: all as EXPECT says.
