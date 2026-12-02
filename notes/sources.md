# External sources

Published figures we compare our numbers with. The ones used in the check
report are entered, with their exact published values, units, conversions
and links, in `data/external/benchmarks.csv`; step 03 puts them next to ours
(`checks/03_describe.md`, section "External benchmarks"). Accessed
2026-11-26 unless the CSV says otherwise.

How to add a benchmark: one row in the CSV, with the value exactly as
published (`published`, `published_unit`), the value in EUR/MWh or hours
(`comparable`), how you got from one to the other (`conversion`), the
source and the link. Prefer official sources (regulators, exchanges,
industry statistics) to news and aggregators.

## Used in the check report

| zone | what | source | kind |
|---|---|---|---|
| FI, EE | yearly mean price 2023, 2024 | [ERR News: Estonia's electricity prices remained high in 2024](https://news.err.ee/1609564663/estonia-s-electricity-prices-remained-high-in-2024-dipped-only-a-little) | news, quoting Nord Pool |
| FI | yearly mean price 2025 | [euenergy.live: Finland 2025](https://euenergy.live/finland/2025) | aggregator of ENTSO-E data; method not documented |
| FI | negative and zero-price hours 2023, 2024 | [Energiateollisuus: Sähkövuosi 2024 (PDF)](https://energia.fi/wp-content/uploads/2025/01/Sahkovuosi-2024_20250115.pdf) | industry statistics; chart without labels in the text |
| FI | negative or zero hours 2024: 900 | [Verkkouutiset, quoting Energiateollisuus](https://www.verkkouutiset.fi/a/nain-paljon-sahkon-hinnassa-oli-nolla-tai-negatiivisia-tunteja-viime-vuonna/) | news, quoting industry statistics |
| DE | yearly mean price and negative hours 2023, 2024 | [Bundesnetzagentur: 2024 electricity market data](https://www.bundesnetzagentur.de/SharedDocs/Pressemitteilungen/EN/2025/20250103_SMARD.html) | regulator |
| DE | yearly mean price and negative hours 2025 | [Bundesnetzagentur: 2025 electricity market data](https://bundesnetzagentur.de/SharedDocs/Pressemitteilungen/EN/2026/20260104_SMARD.html) | regulator |
| SE1, SE3 | yearly mean price 2024 (öre/kWh incl. VAT) | [boio.se: Elpris 2024 per elområde](https://boio.se/el/elpris-historik/2024) | consumer site |
| (SE) | EUR/SEK 2024 average 11.4325 (ECB reference rates) | [Suomen Pankki: average annual exchange rates 2024](https://suomenpankki.fi/en/statistics/interest-rates-and-exchange-rates/exchange-rates/average-annual-exchange-rates-for-the-year-2024) | central bank |

## Tariffs (step 04): `data/external/tariff_law.csv`, `distribution_tariffs.csv`

| what | source |
|---|---|
| electricity tax and strategic stockpile fee | [Vero: tax rates on electricity](https://vero.fi/en/businesses-and-corporations/taxes-and-charges/excise-taxation/sahkovero/Tax-rates-on-electricity-and-certain-fuels/), [Caruna: fee rises 1 April 2026](https://caruna.fi/en/news/strategic-stockpile-fee-included-electricity-tax-will-increase-1-april-2026) |
| VAT 10 % on electricity 2022-12-01..2023-04-30 | [Ministry of Finance](https://vm.fi/-/sahkon-ja-henkilokuljetusten-arvonlisaveroa-alennetaan), [MTV Uutiset](https://www.mtvuutiset.fi/artikkeli/sahkon-arvonlisavero-nousee-vappupaivana-entiselle-tasolleen/8686914) |
| distribution fees | [Caruna Oy](https://caruna.fi/en/products-and-services/home-and-real-estate/network-service-price-lists/network-service-rates-caruna), [Oulun Sähköverkko](https://production.oulunenergia.fi/globalassets/tiedostot/sahkoverkot/oes_hinnasto_01012026.pdf), [PKS Sähkönsiirto](https://pkssahkonsiirto.fi/wp-content/uploads/pkss_verkkopalveluhinnasto_01082026.pdf), [Kuopion Sähköverkko](https://www.kuopionenergia.fi/wp-content/uploads/2026/08/ke_sahkoverkon_verkkopalveluhinnasto_20260814.pdf) (2.56 c/kWh, close to Oulu; not in the table) |
| feed-in fee 0 for small producers | [Caruna: production price list](https://caruna.fi/en/products-and-services/home-and-real-estate/network-service-price-lists/network-service-fees), Kuopio (above) |
| buy margin | [Väre exchange electricity, 0.49 c/kWh incl. VAT](https://www.helen.fi/en/campaigns/vare/exchange-electricity), [Helen Market Price Electricity, 3.02 incl. VAT](https://helen.fi/en/electricity/electricity-products-and-prices/marketpriceelectricity) |
| sell margin (surplus buyers deduct 0.2-0.6 c/kWh) | [STT: comparison of surplus purchase contracts, June 2024](https://www.sttinfo.fi/tiedote/70348920/sahkon-pientuotannon-ostosopimukset-vertailussa-nama-yhtiot-ostavat-ylijaamasahkoa-ilman-valityskuluja?lang=fi) |
| EUR/SEK (benchmarks) | [Suomen Pankki](https://suomenpankki.fi/en/statistics/interest-rates-and-exchange-rates/exchange-rates/average-annual-exchange-rates-for-the-year-2024) |
| home batteries earn mainly from reserves (sellers' estimates) | [Taloustaito: Kotiakusta rahasampo vai riskibisnes?](https://www.taloustaito.fi/koti/kotiakusta-rahasampo-vai-sittenkin-riskibisnes/) |

## Installed home battery prices (step 06): `data/external/battery_prices.csv`

| what | source |
|---|---|
| Elisa Kotiakku 14-42 kWh, hardware prices and installation from 1499 EUR; also estimates FCR-D reserve income | [Elisa](https://elisa.fi/kotiakku/) |
| University of Turku / Turku UAS study: 13.5 kWh for 9000 EUR installed; solar self-consumption break-even at most 185 EUR/kWh | [press release 28.5.2026](https://www.sttinfo.fi/tiedote/72081637/kotiakut-eivat-ole-viela-taloudellisesti-kannattavia-suomessa-oman-aurinkosahkon-varastointiin), Journal of Energy Storage, doi 10.1016/j.est.2026.121301 |
| EUPD Research: European average 711 EUR/kWh for residential storage up to 20 kWh, -46.6 % since H1 2023 | [Balkan Green Energy News](https://balkangreenenergynews.com/price-of-residential-battery-storage-in-europe-drops-over-50-in-two-years/) (the article's period labels are inconsistent) |

## Other useful sources (not in the table)

- [Energiateollisuus: Sähkövuosi 2025 (PDF)](https://energia.fi/wp-content/uploads/2026/01/Sahkovuosi-2025_v1.pdf):
  prices only inflation-adjusted (about 40 EUR/MWh for 2025), so not
  comparable with our nominal means; a 2025 hours chart we could not read
  reliably.
- [Energiateollisuus: Sähkövuosi 2023 (PDF)](https://energia.fi/wp-content/uploads/2024/01/Sahkovuosi-2023.pdf)
  and [Electricity price statistics 2023 (PDF)](https://energia.fi/wp-content/uploads/2024/01/Electricity-price-statistics-2023.pdf)
- [Elering: 2025 market summary (Estonian, PDF)](https://elering.ee/sites/default/files/2026-02/2025%20turu%20kokkuv%C3%B5te.pdf)
- [Konkurentsiamet: 2024 electricity and gas market summary](https://aastaraamat.konkurentsiamet.ee/en/aastaraamat-2024-trends-and-overviews/2024-electricity-and-gas-market-summary)
- [Energimarknadsinspektionen: weekly market reports](https://ei.se/download/18.8ab5cf19afccf9b8a233b6/1765870285384/L%C3%A4get-p%C3%A5-elmarknaden-vecka-50-2025.pdf)
  (weekly, not yearly, prices for the Swedish areas)
- Electricity Maps 2025 reviews: [Finland](https://www.electricitymaps.com/grid-in-review-2025/finland),
  [Estonia](https://www.electricitymaps.com/grid-in-review-2025/estonia),
  [Sweden](https://www.electricitymaps.com/grid-in-review-2025/sweden)

## Lessons

- A chart without labels in the PDF text cannot be read with confidence.
  Matching our own numbers is not proof (that is circular); the FI reading
  was confirmed by a figure stated in words (900 negative or zero hours in
  2024).
- Secondary sources may average differently and not say how (FI 2025).
  Prefer the regulator or the exchange; the German regulator matches us to
  the cent.

## Academic and other references (step 08)

All in `data/external/references.csv`, with how each was checked; the check
report `checks/08_paper.md` lists those not fully verified.

## Lessons (references)

- A press release may name only some authors (Karttunen et al.: 2 of 7).
- Software is often cited with the wrong author order (PuLP: Dunning first).
- A DOI remembered is not a DOI verified: if no page shows it, leave it out.
