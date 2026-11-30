# Check report 04_tariff: Household buy and sell prices

Written by `code/04_tariff.py`. Rerun with `python run_all.py --steps 04`.

Zone **FI**, tariff **household**. For each interval of step 02, the price a household pays when the battery charges (buy) and gets when it discharges into the grid (sell), in EUR/MWh (10 EUR/MWh = 1 c/kWh).

`buy = (spot + buy margin + distribution fee + electricity tax) x (1 + VAT)`  
`sell = spot - sell margin - feed-in fee`

## The parts, and where they come from

| part | valid | value | source |
|---|---|---|---|
| vat | 2021-01-01 to 2022-11-30 | 24 % | [source](https://vm.fi/-/sahkon-ja-henkilokuljetusten-arvonlisaveroa-alennetaan) |
| vat | 2022-12-01 to 2023-04-30 | 10 % | [source](https://vm.fi/-/sahkon-ja-henkilokuljetusten-arvonlisaveroa-alennetaan) |
| vat | 2023-05-01 to 2024-08-31 | 24 % | [source](https://www.mtvuutiset.fi/artikkeli/sahkon-arvonlisavero-nousee-vappupaivana-entiselle-tasolleen/8686914) |
| vat | 2024-09-01 onwards | 25.5 % | [source](https://www.vero.fi/yritykset-ja-yhteisot/verot-ja-maksut/arvonlisaverotus/arvonlisaveroprosentit/yleinen-arvonlisaverokanta-nousee-syyskuussa/) |
| electricity tax | 2021-01-01 to 2026-03-31 | 2.253 c/kWh excl. VAT | [source](https://vero.fi/en/businesses-and-corporations/taxes-and-charges/excise-taxation/sahkovero/Tax-rates-on-electricity-and-certain-fuels/) |
| electricity tax | 2026-04-01 onwards | 2.325 c/kWh excl. VAT | [source](https://caruna.fi/en/news/strategic-stockpile-fee-included-electricity-tax-will-increase-1-april-2026) |
| distribution fee | Caruna Oy, General Distribution, from 2024-09-01 | 4.19 c/kWh excl. VAT | [source](https://caruna.fi/en/products-and-services/home-and-real-estate/network-service-price-lists/network-service-rates-caruna) |
| feed-in fee | small producers | 0 c/kWh | [source](https://caruna.fi/en/products-and-services/home-and-real-estate/network-service-price-lists/network-service-rates-caruna) |
| buy margin | choice buy_margin | 0.39 c/kWh excl. VAT | see notes/sources.md |
| sell margin | choice sell_margin | 0.30 c/kWh | see notes/sources.md |

Simplifications: the distribution fee and the margins are today's, applied to every year; fixed monthly fees are left out, because the household pays them with or without a battery. Selling: a private household charges no VAT and pays no electricity tax on what it sells.

## A worked example

With the rates of the last day in the data (2026-10-31, daytime):

| spot | buy | sell | gap buy - sell |
|---|---|---|---|
| 0.00 | 86.66 | -3.00 | 89.66 |
| 50.00 | 149.41 | 47.00 | 102.41 |
| 100.00 | 212.16 | 97.00 | 115.16 |

To earn anything, the battery must sell at a spot price at least 90 EUR/MWh above the one it bought at (more when prices are high, because of the VAT on spot), plus the losses (round trip 90%). For comparison: step 03 found a mean daily 2-hour spread of about 98 EUR/MWh for FI over 2022-2026.

## Per year

| year | mean spot | mean buy | mean sell | mean gap | days a trade can pay |
|---|---|---|---|---|---|
| 2022 | 154.04 | 272.00 | 151.04 | 120.96 | 73 % |
| 2023 | 56.46 | 148.23 | 53.46 | 94.76 | 25 % |
| 2024 | 45.57 | 141.81 | 42.57 | 99.23 | 24 % |
| 2025 | 40.47 | 136.54 | 37.47 | 99.07 | 35 % |
| 2026 | 57.46 | 158.50 | 54.46 | 104.04 | 31 % |

'Days a trade can pay': days where the best selling price, after the round-trip losses, is above the cheapest buying price. On other days the battery should do nothing, and step 05 does not need to optimise them.

EXPECT, from the worked example: a gap of about 90 EUR/MWh plus the VAT share of the spot price, so the largest gap in the year with the highest prices (2022 for FI). With tariff=wholesale the gap is 0 and a trade can pay on almost every day.

## A typical day

2025-12-01: the day with the median 2-hour spot spread of its year (64.63 EUR/MWh).

![04_example_day.svg](../figures/04_example_day.svg)

EXPECT: buy lies far above spot (fees, tax, VAT) and moves a little more than spot (VAT on spot); sell lies just below spot.

## The output file: `data/processed/tariff_prices.parquet`

| column | meaning |
|---|---|
| time_utc, day, minutes | as in step 02 |
| spot | day-ahead price, EUR/MWh |
| buy_eur_mwh | what the household pays per MWh it takes from the grid |
| sell_eur_mwh | what the household gets per MWh it feeds into the grid |

70872 rows.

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

- The parts: each value matches its source.
- The worked example: buy = (spot + parts) x (1 + VAT), by hand.
- Per year: the gap is the size the worked example suggests.
- The typical day looks like a normal day, and the three lines sit where EXPECT says.
