# Operational Grid Emission Factors by Country (209 countries, 2000–2025)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25444050.svg)](https://doi.org/10.5281/zenodo.25444050)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

Grid electricity emission factors for **209 countries and territories, every year from 2000 to 2025**, in kg CO2e per kWh generated. Every country is calculated with **one method and one boundary**: what power plants emit while they run (fuel burned, plus the gas geothermal plants release). That is the boundary the GHG Protocol uses for **location-based Scope 2**. Each row also gives the upstream fuel-supply figure for Scope 3 category 3, the grid loss rate, the fuel mix, the plant emission rate behind each fuel, an uncertainty range and the government factor where one exists.

- **Built for the gaps.** We found national grid factors from only 24 governments in our database, and they draw the boundary in different places. This dataset gives every country a figure on the same basis, so sites in Kenya, Germany and Viet Nam can be compared or reported together.
- **Checked twice.** Against 13 government factors that compare like for like, the typical gap is **4.0%** (80% within 9.0%, largest 11.2%). Against the European Environment Agency's figures for every EU country, which we never tuned to, the typical gap is 9.3% where nothing is flagged.
- **Open and reproducible.** Every input has an open licence. The scripts in this repository rebuild the published CSV byte for byte from the original downloads.
- **Not life-cycle.** Life-cycle carbon intensities add fuel supply and plant construction and use typical values per fuel. Here the upstream part is a separate column, so it is never double counted against Scope 3.

Lookup, charts, method and both accuracy tables: **https://greencalculus.com/methodology/operational-grid-emission-factors/**

Also on [Kaggle](https://www.kaggle.com/datasets/greencalculus/operational-grid-emission-factors-by-country), with the same files under stable names.

Cite the concept DOI **10.5281/zenodo.25444050**, which always resolves to the latest version. Version 1.2.0 is 10.5281/zenodo.25444051.

## Latest figures for 20 large economies

Operational factor for the latest year Ember reports, kg CO2e per kWh generated.

| Country | Year | Operational | Range | Upstream (Scope 3.3) | Ember life-cycle | Government factor |
|---|---|---|---|---|---|---|
| South Africa | 2025 | 0.812 | ±12% | 0.142 | 0.699 | |
| Indonesia | 2025 | 0.725 | ±12% | 0.128 | 0.705 | |
| India | 2025 | 0.681 | ±12% | 0.119 | 0.666 | 0.675 (CO2, CEA) |
| Poland | 2025 | 0.631 | ±30% | 0.112 | 0.591 | |
| Australia | 2025 | 0.535 | ±12% | 0.094 | 0.518 | |
| Saudi Arabia | 2025 | 0.518 | ±12% | 0.100 | 0.676 | |
| China | 2025 | 0.516 | ±30% | 0.091 | 0.528 | |
| Türkiye | 2025 | 0.475 | ±12% | 0.077 | 0.476 | |
| Japan | 2025 | 0.456 | ±12% | 0.081 | 0.474 | |
| Viet Nam | 2025 | 0.452 | ±12% | 0.079 | 0.459 | |
| Egypt | 2025 | 0.428 | ±12% | 0.077 | 0.559 | |
| South Korea | 2025 | 0.389 | ±12% | 0.068 | 0.418 | |
| United States | 2025 | 0.337 | ±12% | 0.058 | 0.384 | |
| Mexico | 2025 | 0.335 | ±12% | 0.057 | 0.481 | |
| Germany | 2025 | 0.308 | ±30% | 0.057 | 0.334 | |
| Nigeria | 2025 | 0.300 | ±12% | 0.050 | 0.425 | |
| United Kingdom | 2025 | 0.157 | ±12% | 0.031 | 0.218 | 0.131 incl. imports; 0.156 UK generation |
| Kenya | 2025 | 0.116 | ±30% | 0.015 | 0.092 | |
| Brazil | 2025 | 0.061 | ±12% | 0.013 | 0.109 | 0.046 (CO2, MCTI) |
| France | 2025 | 0.028 | ±30% | 0.006 | 0.041 | |

Government factors are shown where the government's figure is for the same year. Where a government publishes a grid factor, use it for location-based Scope 2; see [Which factor to use](#which-factor-to-use).

## Files

| File | Rows | What it holds |
|---|---|---|
| `data/grid-operational-estimates-1.2.0.csv` | 5,287 | One row per country and year, 2000–2025, 29 columns |
| `data/validation-1.2.0.csv` | 24 | Each national government grid factor beside our estimate on the same basis, with the gap |
| `data/validation-eea-1.2.0.csv` | 54 | The European Environment Agency's figures for the 27 EU countries, 2023 and 2010, beside our estimate, with whether each falls inside our range |
| `datapackage.json` | | Frictionless Data descriptor: every column, type and unit |
| `CITATION.cff` | | How to cite, read by GitHub and Zenodo |
| `scripts/` | | `build_dataset.py` and `validate.py`, which rebuild the three CSVs |
| `inputs/` | | Rates, comparison figures and source list the scripts read (see below) |

## Columns

| Column | Meaning |
|---|---|
| `iso3`, `country`, `year` | ISO 3166-1 alpha-3 code, Ember's country name, data year |
| `operational_kg_co2e_per_kwh` | What power plants emit while they run, per kWh generated: fuel combustion (CO2, CH4, N2O) plus geothermal reservoir gas. IPCC AR5 GWP100 |
| `operational_kg_co2_per_kwh` | The same, CO2 only, for comparing with government factors that count CO2 alone |
| `uncertainty_pct` | ± range in percent: 12 where nothing is flagged, 15, 20 or 30 where a flag applies. Set from the two accuracy checks |
| `upstream_kg_co2e_per_kwh` | Well-to-tank emissions of the fuels burned, per kWh generated (Scope 3 category 3). Do not add to Scope 2 |
| `lifecycle_ember_kg_co2e_per_kwh` | Ember's life-cycle intensity, for reference |
| `td_loss_rate_pct_latest_wb` | World Bank transmission and distribution losses, % of output, latest year available |
| `fossil_share_pct`, `coal_share_pct`, `gas_share_pct`, `oil_share_pct`, `bio_share_pct`, `geothermal_share_pct` | Share of generation by source (Ember). Oil means oil and other fossil fuels |
| `coal_rate_g`, `gas_rate_g`, `oil_rate_g` | Fleet emission rate used for each fuel, g CO2e per kWh |
| `geothermal_rate_g`, `geothermal_rate_basis` | Reservoir-gas rate used, and whether it is a national figure (ISO3 code) or the ESMAP global average (`default`) |
| `rate_basis` | Where each rate came from: `gem` = this country's plants (Global Energy Monitor), `us_default` = US fleet rate, `oil_shale` = measured oil shale rate |
| `chp_capacity_share_pct` | Combined heat-and-power share of fossil capacity (Global Energy Monitor) |
| `flags` | `chp_not_allocated`, `geothermal_default_rate`, `geothermal_dated_rate`, `us_fleet_default_used`, `other_renewables_not_modelled` |
| `official_kg_per_kwh`, `official_gas`, `official_source` | Government grid factor for this country and year, where one exists |
| `boundary`, `method`, `licence` | Stated in words on every row |

## Method

**Operational factor = Σ (share of generation by fuel × that country's fleet emission rate for the fuel) ÷ total generation.**

1. **Generation by fuel**: [Ember yearly electricity data](https://ember-energy.org/data/yearly-electricity-data/), release file of 1 December 2026 (CC BY 4.0).
2. **Coal**: the US coal fleet rate measured in [US EPA eGRID2023](https://www.epa.gov/egrid) (1,018 g CO2e/kWh, largely from continuous emission monitors), scaled for each country by the generation-weighted heat rate and coal emission factor of its units in Global Energy Monitor's [Global Coal Plant Tracker](https://globalenergymonitor.org/projects/global-coal-plant-tracker/) (July 2026), against the same calculation for the US fleet.
3. **Gas and oil**: each country's capacity by technology (combined cycle, gas turbine, steam turbine, engine) from the [Global Oil and Gas Plant Tracker](https://globalenergymonitor.org/projects/global-oil-gas-plant-tracker/) (August 2026), times eGRID's measured US rate for each technology at electricity-only plants, weighted by how much each technology typically runs.
4. **Oil shale**: Ember files it under other fossil fuels. Estonia (every year) and Jordan's Attarat plant (from 2023) use 1,010 g CO2/kWh, measured in full-scale tests of Estonian oil shale boilers ([Plamus et al. 2011](https://doi.org/10.3176/oil.2011.1S.04)).
5. **Bioenergy**: methane and nitrous oxide only, from eGRID biomass plants. Biogenic CO2 is reported outside the scopes under the GHG Protocol.
6. **Geothermal**: CO2 released from the reservoir fluid. New Zealand 53.5 g CO2e/kWh (national greenhouse gas inventory, category 1.B.2.d, 2024), United States 27.5 g (eGRID2023, 63 plants), Iceland 36, Italy 330 and Türkiye 1,050 g ([ESMAP 2016](https://doi.org/10.1596/24691)), and ESMAP's global average of 122 g for the 14 other countries with geothermal plants.
7. **Past years**: each year's fleet is rebuilt from unit start and retirement years.
8. **Upstream**: combustion emissions × the well-to-tank ratio for each fuel in the [UK Government GHG Conversion Factors 2026](https://www.gov.uk/government/collections/government-conversion-factors-for-company-reporting).

IPCC default emission factors were not used, because their terms do not allow redistribution. Every input carries an open licence.

## Accuracy

**Against government factors.** We compared the estimate with all 24 national government grid factors in the GreenCalculus database, after putting each on the same boundary where the publisher says how: grid losses taken out, imports taken out of the denominator, CO2 compared with CO2. For the United Kingdom we used the government's own figure for UK generation, which leaves out imports. For the **13 that compare like for like**:

| Median gap | Mean gap | 80% within | Largest |
|---|---|---|---|
| 4.0% | 4.8% | 9.0% | 11.2% (Canada) |

Nine factors use a boundary that cannot be converted (imports at exporters' factors, consumption basis, heat allocation in CHP plants) and are listed but not scored. Two below 0.05 kg/kWh are compared in grams. The United States is left out because the plant rates come from eGRID; eGRID's 2023 national average is 0.350 and the method gives 0.343.

**Against the European Environment Agency.** The EEA publishes an emission intensity of electricity for each EU country. It counts main power producers only, divides by gross output and gives part of each heat-and-power plant's emissions to heat, so this comparison is shown, not scored. For 2023, across 23 countries above 60 g/kWh, the median gap is 16.4%: **9.3%** for the 7 countries with nothing flagged and 17.6% for the 16 with many heat-and-power plants. All 13 like-for-like government factors and 17 of the 23 EEA figures fall inside the range each row gives.

## Which factor to use

- **The government publishes a grid factor**: use it for location-based Scope 2. Use this dataset beside it to compare countries.
- **No government factor**: use the operational estimate, cite the version and the DOI, give its range, and say it is an estimate.
- **Comparing countries on one basis**, for example ranking sites or modelling a move: use the operational estimate everywhere.
- **Scope 3 category 3**: use `upstream_kg_co2e_per_kwh` and the loss rate. Keep both out of the Scope 2 line.
- **Market-based Scope 2**: use supplier factors, certificates or a residual mix, not a grid average.

## Rebuild it yourself

```bash
pip install openpyxl
# Download the inputs listed in inputs/sources.json into raw/ (or point GRIDOP_RAW at them):
#   Ember yearly electricity data (global CSV), eGRID2023 rev2 metric workbook,
#   GEM Global Coal Plant Tracker (July 2026) and Global Oil and Gas Plant Tracker (August 2026)
python3 scripts/build_dataset.py   # writes data/grid-operational-estimates-1.2.0.csv
python3 scripts/validate.py        # writes both validation CSVs and prints the accuracy figures
```

With the input files named in `inputs/sources.json`, the output matches the published CSVs byte for byte. Global Energy Monitor's plant-level files are not redistributed here; download them from Global Energy Monitor, free, under CC BY 4.0. `inputs/` holds what the scripts read beyond those downloads: geothermal rates with their sources, the EEA comparison figures, the World Bank loss rates and the 24 government factors used for validation.

## Known limits

- **Heat-and-power plants.** All of their fuel is counted against electricity, so countries where they are over 30% of fossil capacity are flagged, usually lean high and carry ±30%.
- **Geothermal.** Only New Zealand and the United States have a current national rate. Iceland, Italy and Türkiye use 2013–2014 survey averages; other countries use a global average that single plants exceed or undercut widely.
- **Plant rates by technology come from US plants.** Each country's coal efficiency and gas technology mix are taken into account; finer differences are not.
- **Early years are less certain.** Against the EEA's 2010 figures the median gap is 21.0%, and countries with many heat-and-power plants run a median 23% above them.
- **Bulgaria** sits 36% above the EEA's 2023 figure with nothing flagged. Part of it is our coal rate (1,195 g/kWh against 1,100–1,130 g per gross kWh reported by Maritsa East 2 for 2022–2024, [doi:10.3390/engproc2026122018](https://doi.org/10.3390/engproc2026122018)); the rest is most likely heat-and-power allocation and the EEA's main-activity boundary. Use the EEA's figure for Bulgaria.
- **Malaysia** likely leans low: the coal tracker's modelled efficiency gives 899 g/kWh for coal, while the Energy Commission's Peninsular factor (0.74) implies about 1,040 g. Use the Commission's factor for your grid.
- **Upstream ratios** are UK supply-chain ratios applied worldwide.

## Sources and licences

| Source | Used for | Licence |
|---|---|---|
| Ember, Yearly Electricity Data (1 Dec 2026) | Generation by fuel, life-cycle reference | CC BY 4.0 |
| US EPA, eGRID2023 rev2 | Measured US fleet and technology rates, US geothermal | Public domain |
| Global Energy Monitor, Global Coal Plant Tracker (July 2026) | Coal fleet heat rates and fuel factors | CC BY 4.0 |
| Global Energy Monitor, Global Oil and Gas Plant Tracker (August 2026) | Gas and oil technology mix, CHP share | CC BY 4.0 |
| UK DESNZ, GHG Conversion Factors 2026 | Upstream ratios; UK comparison | Open Government Licence v3.0 |
| World Bank, EG.ELC.LOSS.ZS | Transmission and distribution losses | CC BY 4.0 |
| NZ Ministry for the Environment, Greenhouse Gas Inventory 1990–2024 | New Zealand geothermal rate | CC BY 4.0 |
| Fridriksson et al. (2016), ESMAP Technical Report 009/16, doi:10.1596/24691 | Geothermal rates | CC BY 3.0 IGO |
| Plamus et al. (2011), Oil Shale 28(1S), doi:10.3176/oil.2011.1S.04 | Oil shale rate (one value cited) | Cited as a fact |
| European Environment Agency, GHG emission intensity of electricity generation | Second accuracy check only | CC BY 4.0 |

Only country-level figures are published. No plant-level records are redistributed.

## How to cite

> GreenCalculus (2026). *Operational Grid Emission Factors by Country, 2000–2025* (Version 1.2.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25444050

```bibtex
@dataset{greencalculus_gridop_2026,
  author    = {Say, Jeremiah and {GreenCalculus}},
  title     = {Operational Grid Emission Factors by Country, 2000--2025},
  year      = {2026},
  version   = {1.2.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25444050},
  url       = {https://doi.org/10.5281/zenodo.25444050}
}
```

Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use it, change it, build paid products on it; credit "GreenCalculus operational grid emission factors" with the DOI or a link to the method page.

## Updates

A weekly check compares the inputs with what Ember and Global Energy Monitor publish. When either changes, the release is rebuilt, both checks are run again, and a rebuild that compares worse with the government factors is held for review. New Zealand's inventory is re-read each April and the EEA comparison each December. Every release is a new version under the same concept DOI, and earlier versions stay downloadable so past reports can be reproduced.

The same figures are in the GreenCalculus API, with no key needed to read them: `https://api.greencalculus.com/v1/factors?section=grid_operational` (keys `grid.<iso3>.electricity.operational_estimate` and `grid.<iso3>.electricity.upstream_estimate`). Get started in one minute: https://greencalculus.com/developers/?ref=github

## Related

- [Grid electricity emission factors by country: every government factor, with sources](https://greencalculus.com/data/grid-electricity-emission-factors/) ([DOI 10.5281/zenodo.20612874](https://doi.org/10.5281/zenodo.20612874))
- [Scope 2 electricity methodology](https://greencalculus.com/methodology/scope-2-electricity/)
- [All GreenCalculus open data](https://greencalculus.com/data/)

Built by [GreenCalculus](https://greencalculus.com/), which publishes sourced emission factors, calculators and methods for greenhouse gas accounting. Every factor in its database carries the publisher, document and cell it came from. Dataset author: Jeremiah Say ([ORCID 0009-0009-2025-7691](https://orcid.org/0009-0009-2025-7691)).
