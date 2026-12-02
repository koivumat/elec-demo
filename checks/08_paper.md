# Check report 08_paper: Paper: numbers, tables and references

Written by `code/08_paper.py`. Rerun with `python run_all.py --steps 08`.

The paper (`paper/paper.tex`) takes its numbers from `results/07_numbers.tex` and `results/08_numbers.tex`, its tables from `results/08_tab_*.tex`, its figures from `figures/07_*.pdf`, and its references from `data/external/references.csv`. Compile with `python run_all.py --latex`.

## References, and how each was checked

**Not fully verified: 4 of 19.** `gelman2014`: title, volume, issue, page and DOI seen on the article page; the authors only in a BibBase record's address, not on a page we could read. `schmidt2019`: issue and page numbers not verified and therefore left out. `steegen2016`: authors' first-name initials not confirmed on a page; DOI (probably 10.1177/1745691616658637 from the journal's URL) and page numbers not verified and left out. `eupd2026`: secondary report of an EUPD Research study we could not access; the article's period labels are inconsistent.

| key | verified | checked against | note |
|---|---|---|---|
| bradbury2014 | yes | https://ideas.repec.org/a/eee/appene/v114y2014icp512-519.html |  |
| bnetza2026 | yes | https://bundesnetzagentur.de/SharedDocs/Pressemitteilungen/EN/2026/20260104_SMARD.html | one of the benchmarks in step 03 (all in notes/sources.md) |
| caruna2024 | yes | https://caruna.fi/en/products-and-services/home-and-real-estate/network-service-price-lists/network-service-rates-caruna |  |
| dunning2011 | yes | https://optimization-online.org/2011/09/3178/ | author order as on Optimization Online (often cited with Mitchell first) |
| elisa2026 | yes | https://elisa.fi/kotiakku/ | retail page; prices change |
| entsoepy | yes | https://github.com/EnergieID/entsoe-py |  |
| entsoe | yes | https://transparency.entsoe.eu | data source of steps 01-03 |
| verostorage2019 | yes | https://vero.fi/syventavat-vero-ohjeet/ohje-hakusivu/56206/energiaverotus/ | archived guidance; does not say whether household batteries qualify |
| vero2026 | yes | https://vero.fi/en/businesses-and-corporations/taxes-and-charges/excise-taxation/sahkovero/Tax-rates-on-electricity-and-certain-fuels/ | VAT periods and distribution tariffs: data/external/tariff_law.csv and distribution_tariffs.csv |
| gelman2014 | partly | https://www.americanscientist.org/node/3579 | title, volume, issue, page and DOI seen on the article page; the authors only in a BibBase record's address, not on a page we could read |
| huangfu2018 | yes | https://link.springer.com/article/10.1007/s12532-017-0130-5 | the usual reference for the HiGHS solver |
| karttunen2026 | yes | https://www.utupub.fi/bitstreams/07c92498-11af-41b3-b0c7-98b9c7d55331/download | full title from the University of Turku press release; the rest from the open-access copy |
| schmidt2019 | partly | https://prod.sdgresources.relx.com/node/819 and https://sciencedaily.com/releases/2019/01/190109114824.htm | issue and page numbers not verified and therefore left out |
| sdac2025 | yes | https://nemo-committee.eu/assets/files/15-minute-mtu-in-sdac-was-implemented.pdf |  |
| sioshansi2009 | yes | https://ideas.repec.org/a/eee/eneeco/v31y2009i2p269-277.html | DOI not verified and therefore left out |
| steegen2016 | partly | https://www.psychologicalscience.org/journals/perspectives/1745691616658637/ and https://escholarship.org/content/qt54f712t3/qt54f712t3.pdf | authors' first-name initials not confirmed on a page; DOI (probably 10.1177/1745691616658637 from the journal's URL) and page numbers not verified and left out |
| eupd2026 | partly | https://balkangreenenergynews.com/price-of-residential-battery-storage-in-europe-drops-over-50-in-two-years/ | secondary report of an EUPD Research study we could not access; the article's period labels are inconsistent |
| walawalkar2007 | yes | https://ideas.repec.org/a/eee/enepol/v35y2007i4p2558-2568.html | DOI not verified and therefore left out |
| zakeri2016 | yes | https://vbn.aau.dk/da/publications/value-of-energy-storage-in-the-nordic-power-market-benefits-from- |  |

'yes': authors, year, title, venue and volume/pages (and the DOI, when given) seen on the page in the second column. 'partly': some details could not be confirmed; they are left out of the entry or named in the note.

## Numbers in the text, and where they come from

| macro | value | from | what |
|---|---|---|---|
| `\CheapHour` | 03 | `data/processed/prices.parquet` | cheapest hour (Helsinki) |
| `\MorningPeak` | 09 | `data/processed/prices.parquet` | dearest morning hour |
| `\EveningPeak` | 19 | `data/processed/prices.parquet` | dearest evening hour |
| `\NBench` | 10 | `results/03_benchmarks.csv` | published yearly means compared |
| `\NBenchExact` | 8 | `results/03_benchmarks.csv` | of them within 0.01 EUR/MWh |
| `\BenchMaxDiff` | 0.23 | `results/03_benchmarks.csv` | largest difference, EUR/MWh |
| `\WholeBEtwo` | 448 | `results/05_headline.csv` | wholesale break-even incl. 2022 |
| `\WholeWearBE` | 228 | `results/06_scenarios.csv` | FI wholesale, wear 0.02 |
| `\FavBE` | 133 | `results/06_scenarios.csv` | favourable |
| `\UnfavBE` | 15 | `results/06_scenarios.csv` | unfavourable |
| `\ModelShift` | 9 | `results/06_scenarios.csv` | largest relative change from a modelling detail |
| `\NHouseScen` | 24 | `results/06_scenarios.csv` | household scenarios |
| `\Annuity` | 11.12 | `battery_tools.annuity_factor` | annuity factor |
| `\WholeFIBE` | 327 | `results/06_scenarios.csv` | FI wholesale, wear 0 |

Plus every number of step 07 (`checks/07_slides.md`).

## Tables

| file | from | what |
|---|---|---|
| 08_tab_tariff.tex | data/external/tariff_law.csv, distribution_tariffs.csv, choices | tariff parts |
| 08_tab_benchmarks.tex | results/03_benchmarks.csv | yearly mean prices |
| 08_tab_results.tex | results/05_headline.csv, 05_yearly.csv | main results |
| 08_tab_robustness.tex | results/06_scenarios.csv | one change at a time |
| 08_tab_zones.tex | results/06_scenarios.csv | wholesale break-even by zone |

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

- References: open the 'checked against' links of the ones you will cite in your own work; decide about the ones marked 'partly'.
- The paper's claims stay within step 06's claims and their caveats.
- The numbers in the paper match the check reports of steps 03-06.
