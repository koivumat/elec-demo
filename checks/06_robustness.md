# Check report 06_robustness: Robustness and what the results mean

Written by `code/06_robustness.py`. Rerun with `python run_all.py --steps 06`.

Steps 02-05 rerun (in memory) for 41 scenarios around the current choices: each choice changed to each of its alternatives, one at a time; a most and a least favourable household case; and wholesale arbitrage in every zone. Headline years: the full years from headline_from (2023 2024 2025). Break-even battery price: what a battery may cost per kWh for its discounted earnings to pay for it (step 05).

## The answer under every scenario

| group | scenario | headline years | EUR a year | break-even EUR/kWh | EUR a year incl. 2022 | break-even incl. 2022 | full cycles a year | days traded | earnings from best 10 % of days |
|---|---|---|---|---|---|---|---|---|---|
| now | as chosen now | 2023 2024 2025 | 59 | 66 | 117 | 130 | 82 | 26 % | 83 % |
| one choice | tariff = household_no_tax | 2023 2024 2025 | 91 | 102 | 162 | 180 | 131 | 39 % | 68 % |
| one choice | tariff = wholesale | 2023 2024 2025 | 295 | 327 | 403 | 448 | 695 | 100 % | 36 % |
| one choice | distribution_tariff = caruna_night | 2023 2024 2025 | 80 | 89 | 147 | 163 | 112 | 34 % | 72 % |
| one choice | distribution_tariff = oulu_general | 2023 2024 2025 | 82 | 91 | 148 | 165 | 115 | 35 % | 72 % |
| one choice | distribution_tariff = pks_general | 2023 2024 2025 | 57 | 64 | 114 | 127 | 78 | 24 % | 84 % |
| one choice | buy_margin = 0 | 2023 2024 2025 | 64 | 71 | 124 | 138 | 89 | 27 % | 81 % |
| one choice | buy_margin = 2.41 | 2023 2024 2025 | 41 | 46 | 89 | 99 | 51 | 17 % | 94 % |
| one choice | sell_margin = 0 | 2023 2024 2025 | 62 | 69 | 121 | 134 | 87 | 26 % | 82 % |
| one choice | sell_margin = 0.60 | 2023 2024 2025 | 57 | 63 | 114 | 126 | 77 | 24 % | 85 % |
| one choice | roundtrip_efficiency = 0.85 | 2023 2024 2025 | 52 | 58 | 104 | 115 | 68 | 23 % | 87 % |
| one choice | roundtrip_efficiency = 0.95 | 2023 2024 2025 | 67 | 74 | 131 | 146 | 95 | 28 % | 80 % |
| one choice | battery_kwh = 5 | 2023 2024 2025 | 37 | 82 | 67 | 150 | 96 | 26 % | 81 % |
| one choice | battery_kwh = 20 | 2023 2024 2025 | 86 | 48 | 186 | 103 | 63 | 26 % | 86 % |
| one choice | battery_kw = 2.5 | 2023 2024 2025 | 43 | 48 | 93 | 103 | 63 | 26 % | 86 % |
| one choice | battery_kw = 10 | 2023 2024 2025 | 74 | 82 | 135 | 150 | 96 | 26 % | 81 % |
| one choice | wear_cost = 0.02 | 2023 2024 2025 | 46 | 51 | 96 | 107 | 55 | 18 % | 91 % |
| one choice | wear_cost = 0.05 | 2023 2024 2025 | 32 | 35 | 72 | 80 | 38 | 12 % | 99 % |
| one choice | soc_start = half | 2023 2024 2025 | 54 | 60 | 91 | 101 | 71 | 28 % | 82 % |
| one choice | forbid_simultaneous = no | 2023 2024 2025 | 60 | 66 | 118 | 131 | 83 | 26 % | 83 % |
| one choice | planning_day = market | 2023 2024 2025 | 57 | 63 | 114 | 127 | 80 | 25 % | 84 % |
| one choice | price_resolution = hourly | 2023 2024 2025 | 59 | 65 | 117 | 130 | 82 | 25 % | 84 % |
| one choice | price_resolution = 15min | 2023 2024 2025 | 59 | 66 | 117 | 130 | 82 | 26 % | 83 % |
| one choice | known_anomalies = drop | 2024 2025 | 67 | 74 | 141 | 157 | 88 | 27 % | 80 % |
| economics | lifetime_years = 10 | 2023 2024 2025 | 59 | 48 | 117 | 95 | 82 | 26 % | 83 % |
| economics | lifetime_years = 20 | 2023 2024 2025 | 59 | 80 | 117 | 159 | 82 | 26 % | 83 % |
| economics | discount_rate = 0 | 2023 2024 2025 | 59 | 89 | 117 | 176 | 82 | 26 % | 83 % |
| economics | discount_rate = 0.08 | 2023 2024 2025 | 59 | 51 | 117 | 100 | 82 | 26 % | 83 % |
| economics | headline_from = 2022 | 2022 2023 2024 2025 | 117 | 130 | 117 | 130 | 120 | 37 % | 68 % |
| combined | favourable for the household | 2023 2024 2025 | 120 | 133 | 199 | 222 | 156 | 40 % | 64 % |
| combined | unfavourable for the household | 2023 2024 2025 | 13 | 15 | 35 | 39 | 14 | 7 % | 100 % |
| zone | FI, wholesale, wear 0 | 2023 2024 2025 | 295 | 327 | 403 | 448 | 695 | 100 % | 36 % |
| zone | FI, wholesale, wear 0.02 | 2023 2024 2025 | 205 | 228 | 307 | 341 | 334 | 76 % | 45 % |
| zone | SE1, wholesale, wear 0 | 2023 2024 2025 | 101 | 112 | 122 | 135 | 632 | 99 % | 39 % |
| zone | SE1, wholesale, wear 0.02 | 2023 2024 2025 | 42 | 47 | 62 | 69 | 154 | 43 % | 66 % |
| zone | SE3, wholesale, wear 0 | 2023 2024 2025 | 240 | 267 | 352 | 391 | 645 | 100 % | 31 % |
| zone | SE3, wholesale, wear 0.02 | 2023 2024 2025 | 150 | 167 | 258 | 286 | 346 | 80 % | 40 % |
| zone | EE, wholesale, wear 0 | 2023 2024 2025 | 614 | 683 | 700 | 778 | 787 | 100 % | 26 % |
| zone | EE, wholesale, wear 0.02 | 2023 2024 2025 | 483 | 536 | 568 | 631 | 578 | 99 % | 29 % |
| zone | DE, wholesale, wear 0 | 2023 2024 2025 | 415 | 462 | 484 | 538 | 657 | 100 % | 23 % |
| zone | DE, wholesale, wear 0.02 | 2023 2024 2025 | 302 | 336 | 370 | 411 | 500 | 98 % | 28 % |

Favourable for the household: distribution_tariff=caruna_night, buy_margin=0, sell_margin=0, roundtrip_efficiency=0.95, battery_kw=10, wear_cost=0. Unfavourable: distribution_tariff=pks_general, buy_margin=2.41, sell_margin=0.60, roundtrip_efficiency=0.85, battery_kw=2.5, wear_cost=0.05. The same table: `results/06_scenarios.csv`.

Read the headline years: with known_anomalies=drop, 2023 is no longer a full year and drops out of the headline average, so that row is not comparable with the others (the claims below measure that day directly). 'Days traded' and 'best 10 %' count the headline years only (step 05 counts every day from headline_from, so its share differs slightly).

![06_break_even.svg](../figures/06_break_even.svg)

Each dot: one scenario (not the zone runs). Dashed line: as chosen now. Shaded: installed home battery prices found (below).

## Zones, with wholesale prices

![06_zones.svg](../figures/06_zones.svg)

Household fees are Finnish, so the zones are compared without them. A wear cost cuts the cycling (and the earnings) most where the battery cycles most.

## Installed home battery prices, for comparison

|  | EUR/kWh | what | how | source |
|---|---|---|---|---|
| Elisa 28 kWh | 500 | Finnish retail offer incl. installation | (12499 hardware + 1499 lowest installation) / 28 kWh | [Elisa Kotiakku price list](https://elisa.fi/kotiakku/) |
| Elisa 14 kWh | 621 | Finnish retail offer incl. installation | (7199 hardware + 1499 lowest installation) / 14 kWh | [Elisa Kotiakku price list](https://elisa.fi/kotiakku/) |
| Turku study system | 667 | 13.5 kWh battery incl. installation (study assumption) | 9000 EUR / 13.5 kWh | [University of Turku press release 28.5.2026 (Journal of Energy Storage doi 10.1016/j.est.2026.121301)](https://www.sttinfo.fi/tiedote/72081637/kotiakut-eivat-ole-viela-taloudellisesti-kannattavia-suomessa-oman-aurinkosahkon-varastointiin) |
| EUPD Europe average | 711 | average selling price of residential storage up to 20 kWh in Europe | as published | [EUPD Research EES report via Balkan Green Energy News (updated 2.6.2026)](https://balkangreenenergynews.com/price-of-residential-battery-storage-in-europe-drops-over-50-in-two-years/) |

From `data/external/battery_prices.csv`. Retail prices change quickly (EUPD: about -47 % in two years).

## Not swept, and why

| choice | why |
|---|---|
| bidding_zone | swept under tariff=wholesale only (section 'Zones'): the household fees are Finnish |
| sample_start | the headline uses the full years from headline_from; the sample choices only decide which years exist |
| sample_end | as sample_start |
| incomplete_days | FI has no incomplete day in the sample (step 02), so keep and drop give the same data |

## Interpretation: what the results mean (the agent's reading)

Written by the agent that built the analysis, as a proposal for a person to judge. Each verdict below is computed from the numbers above, so it changes if the numbers do; the wording around it is the agent's.

| claim | verdict | evidence |
|---|---|---|
| Under Finnish household prices, pure grid arbitrage does not pay for a home battery. | supported | In all 24 household scenarios, including 2022 or not, the break-even battery price is at most 222 EUR/kWh ('favourable for the household'), against 500 EUR/kWh for the cheapest installed battery found (Elisa 28 kWh): a factor of 2.3 too low. |
| Even without fees and taxes (wholesale prices), arbitrage alone would not pay for a home battery in FI. | supported, narrowly | Wholesale break-even at most 448 EUR/kWh (wear 0, 2022 included or not), against 500-711 EUR/kWh for the installed home batteries found (10 % below the cheapest). Note: grid-scale batteries cost less per kWh than home ones; we have no source for their price here. |
| With wholesale prices (no fees), the price swings in some neighbouring zones would be large enough to pay for a battery at home-battery prices. | supported | Break-even at or above the cheapest installed price in: EE, wholesale, wear 0 (683); EE, wholesale, wear 0.02 (536). A hypothetical: a household there pays its own fees and taxes, which this run leaves out. It shows that large enough price swings exist. |
| The household fees and taxes, not a lack of price swings, are the main reason household arbitrage earns so little. | supported | The same battery earns 59 EUR a year with household prices and 295 EUR with wholesale prices: the fees and taxes take 80 % of the earnings. But the wholesale earnings are not enough either (claim above), so the fees are the main reason, not the only one. |
| The answer does not hinge on modelling details (start level, LP or MILP, planning day, time resolution). | supported | Changing one of them moves the break-even price by at most 9 % ('soc_start = half': 60 against 66 EUR/kWh). |
| Which assumptions matter most for the answer. | (ranking) | Largest change in the break-even price when one choice changes: tariff 262 EUR/kWh; wear_cost 30 EUR/kWh; distribution_tariff 25 EUR/kWh; buy_margin 20 EUR/kWh; battery_kw 18 EUR/kWh. |
| The earnings depend on a few days with extreme prices. | supported | 83 % of the earnings come from the best 10 % of days; the battery trades on 26 % of days. On 2023-11-24 alone (prices down to -500 EUR/MWh) the battery earned 1.83 EUR, 4 % of that year's earnings. Such days are rare and hard to predict, so past earnings say little about future ones. |
| 2022 was exceptional; an average that includes it overstates what a battery earns in a normal year. | supported | With 2022 the mean is 117 EUR a year, without it 59 EUR (2.0 times as much). |

**Overall.** For the question we asked (a Finnish household battery that only buys from and sells to the grid at day-ahead prices), the answer is a robust no: no single change of assumption, and no combination of the favourable ones, brings the break-even price near what home batteries cost. The numbers are rough (see the limits below), but the gap is large enough that the conclusion does not depend on them. Without fees, the same battery in FI would come to 327 EUR/kWh (448 with 2022), still below the cheapest home battery (500): there the price swings alone are not quite large enough either. In EE it would come to 683, above that price: large enough swings do exist. The two findings worth teaching are why: the fees and taxes on buying swallow most of the price swings, and what is left comes from a handful of extreme days.

## What the results do not show

- **Batteries that serve the home's own use.** Discharging into the home's own consumption saves the full buy price (fees and taxes included), so the fees no longer stand between buying and selling. That is a different question; these results say nothing about it. A 2026 University of Turku study of the solar self-consumption case also found home batteries unprofitable (break-even at most 185 EUR/kWh) ([press release](https://www.sttinfo.fi/tiedote/72081637/kotiakut-eivat-ole-viela-taloudellisesti-kannattavia-suomessa-oman-aurinkosahkon-varastointiin)).
- **Reserve markets.** Batteries can be paid for being available to Fingrid (e.g. FCR-D); Elisa, for example, estimates about 40 EUR a month from FCR-D for its home batteries ([Elisa](https://elisa.fi/kotiakku/)). Reserves can be combined with arbitrage and may be where the money is. Not modelled here (an extension with Fingrid data).
- **The future.** These are past prices. Battery prices are falling, fees and taxes can change, and more wind and solar may widen the price swings. The break-even price says what a battery would need to cost for the past to have paid; it is not a forecast.
- **Other markets and many batteries.** Only the day-ahead market is used (no intraday or balancing markets). One home battery does not move prices; many would narrow the very price swings they earn from.
- **Simplifications.** Today's distribution fee and margins for every year; fixed monthly fees left out; no tax on the household's sales income; wear only as a cost per kWh; no ageing over time, no standby losses.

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

- The table: every scenario ran (no '-' in the headline columns), and the now-row equals step 05's answer.
- The direction of each change makes sense (e.g. a higher margin lowers the earnings, a cheaper night fee raises them).
- The claims: do you agree with the verdicts and with the wording? Which claim would you put in the paper, and which caveat next to it?
- Anything missing from 'What the results do not show'?
