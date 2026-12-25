# Operational Grid Emission Factors by Country (209 countries, 2000–2025)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25444050.svg)](https://doi.org/10.5281/zenodo.25444050)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

Grid electricity emission factors for **209 countries and territories, from 2000 to 2025**, in kg CO2e per kWh generated. The latest year follows Ember's data: 2025 for 95 countries, 2024 for 99 and earlier for 15. Every country is calculated with **one method and one boundary**: what power plants emit while they run (fuel burned, plus the gas geothermal plants release). That is the boundary the GHG Protocol uses for **location-based Scope 2**. For 36 European countries the plant emission rates are **measured** from Eurostat's energy statistics; elsewhere they are modelled from measured US plant rates and each country's own plants. Each row also gives the upstream fuel-supply figure for Scope 3 category 3, the grid loss rate for that year and the emissions it adds per kWh consumed, the fuel mix, the plant emission rate behind each fuel, an uncertainty range and the government factor where one exists.

- **Built for the gaps.** We found national grid factors from only 24 governments in our database, and they draw the boundary in different places. This dataset gives every country a figure on the same basis, so sites in Kenya, Germany and Viet Nam can be compared or reported together.
- **Checked twice.** Against 13 government factors that compare like for like, the typical gap is **3.1%** (80% within 9.0%, largest 11.4%), and every one falls inside the range its row gives. Against the European Environment Agency's figures for every EU country, which we never tuned to, the typical gap is 12.6% for 2023 and 9.2% for 2010.
- **Open and reproducible.** Every input has an open licence. The scripts in this repository rebuild the published CSV byte for byte from the original downloads.
- **Not life-cycle.** Life-cycle carbon intensities add fuel supply and plant construction and use typical values per fuel. Here the upstream part is a separate column, so it is never double counted against Scope 3.

Lookup, charts, method and both accuracy tables: **https://greencalculus.com/methodology/operational-grid-emission-factors/**

Also on [Kaggle](https://www.kaggle.com/datasets/greencalculus/operational-grid-emission-factors-by-country), with the same files under stable names.

Cite the concept DOI **10.5281/zenodo.25444050**, which always resolves to the latest version. Version 1.4.2 is 10.5281/zenodo.25549349; version 1.4.1 is 10.5281/zenodo.25487337; version 1.4.0 is 10.5281/zenodo.25470426; version 1.3.0 is 10.5281/zenodo.25446857; version 1.2.0 is 10.5281/zenodo.25444051.

## Latest figures for 20 large economies

Operational factor for the latest year Ember reports, kg CO2e per kWh generated.

| Country | Year | Operational | Range | Upstream (Scope 3.3) | Ember life-cycle | Government factor |
|---|---|---|---|---|---|---|
| South Africa | 2025 | 0.812 | ±17% | 0.142 | 0.699 | |
| Indonesia | 2025 | 0.725 | ±17% | 0.128 | 0.705 | |
| India | 2025 | 0.681 | ±17% | 0.119 | 0.666 | 0.675 (CO2, CEA) |
| Australia | 2025 | 0.535 | ±17% | 0.094 | 0.518 | |
| Saudi Arabia | 2025 | 0.518 | ±17% | 0.100 | 0.676 | |
| China | 2025 | 0.516 | ±30% | 0.091 | 0.528 | |
| Poland | 2025 | 0.502 | ±17% | 0.089 | 0.591 | |
| Japan | 2025 | 0.456 | ±17% | 0.081 | 0.474 | |
| Viet Nam | 2025 | 0.452 | ±17% | 0.079 | 0.459 | |
| Egypt | 2025 | 0.428 | ±17% | 0.077 | 0.559 | |
| Türkiye | 2025 | 0.427 | ±17% | 0.069 | 0.476 | |
| South Korea | 2025 | 0.389 | ±17% | 0.068 | 0.418 | |
| United States | 2025 | 0.337 | ±17% | 0.058 | 0.384 | |
| Mexico | 2025 | 0.335 | ±17% | 0.057 | 0.481 | |
| Nigeria | 2025 | 0.300 | ±17% | 0.050 | 0.425 | |
| Germany | 2025 | 0.279 | ±17% | 0.051 | 0.334 | |
| United Kingdom | 2025 | 0.157 | ±17% | 0.031 | 0.218 | 0.131 incl. imports; 0.156 UK generation |
| Kenya | 2025 | 0.116 | ±30% | 0.015 | 0.092 | |
| Brazil | 2025 | 0.061 | ±17% | 0.013 | 0.109 | 0.046 (CO2, MCTI) |
| France | 2025 | 0.027 | ±17% | 0.006 | 0.041 | |

Poland, Türkiye, Germany and France use measured European rates (the 2025 rows use Eurostat's 2024 figures, the latest published). Government factors are shown where the government's figure is for the same year. Where a government publishes a grid factor, use it for location-based Scope 2; see [Which factor to use](#which-factor-to-use).

## Files

| File | Rows | What it holds |
|---|---|---|
| `data/grid-operational-estimates-1.4.3.csv` | 5,287 | One row per country and year, 2000–2025, 45 columns |
| `data/validation-1.4.3.csv` | 24 | Each national government grid factor beside our estimate on the same basis, with the gap and the publisher's reuse terms |
| `data/validation-eea-1.4.3.csv` | 54 | The European Environment Agency's figures for the 27 EU countries, 2023 and 2010, beside our estimate, with whether each falls inside our range |
| `datapackage.json` | | Frictionless Data descriptor: every column, type and unit, and each file's size and SHA-256, written by `scripts/datapackage.py` |
| `CITATION.cff` | | How to cite, read by GitHub and Zenodo |
| `scripts/` | | `step2c_eurostat.py` (measured European rates), `build_dataset.py` and `validate.py`, which rebuild the three CSVs, `datapackage.py`, which writes and checks the descriptor, and `release_check.py`, which tests every release (see `RELEASE-CHECKLIST.md`) |
| `DEFINITIONS.md` | | For every column: the formula, the source or standard it follows, and the check that enforces it |
| `RELEASE-CHECKLIST.md` | | The steps every release goes through before it is published |
| `inputs/` | | Eurostat's energy balance files, the EU fuel factors, rates, comparison figures and the source list the scripts read (see below) |

## Columns

| Column | Meaning |
|---|---|
| `iso3`, `country`, `year` | ISO 3166-1 alpha-3 code, Ember's country name, data year |
| `operational_kg_co2e_per_kwh` | What power plants emit while they run, per kWh generated: fuel combustion (CO2, CH4, N2O) plus geothermal reservoir gas. IPCC AR5 GWP100 |
| `operational_kg_co2_per_kwh` | The same, CO2 only, for comparing with government factors that count CO2 alone |
| `operational_g_ch4_per_kwh`, `operational_g_n2o_per_kwh` | Methane and nitrous oxide, grams per kWh generated. See [Gases and warming potentials](#gases-and-warming-potentials) |
| `operational_kg_co2e_ar6_per_kwh` | The operational factor with IPCC AR6 GWP100 instead of AR5 |
| `uncertainty_pct` | ± range in percent: 17 where nothing is flagged, 20 or 30 where a flag applies. Set from the two accuracy checks |
| `upstream_kg_co2e_per_kwh` | Well-to-tank emissions of the fuels burned, per kWh generated (Scope 3 category 3). Do not add to Scope 2 |
| `lifecycle_ember_kg_co2e_per_kwh` | Ember's life-cycle intensity, for reference |
| `td_loss_rate_pct_wb`, `td_loss_rate_year_wb` | World Bank transmission and distribution losses, % of output, for this row's year, and the year used. Where the World Bank has no figure for that year, the latest earlier year up to three years back; otherwise blank |
| `td_loss_pct_of_supply` | Losses as a share of the electricity the grid carries: for a net importer, `td_loss_rate_pct_wb` × generation / (generation + net imports); otherwise equal to `td_loss_rate_pct_wb` |
| `td_loss_kg_co2e_per_kwh_consumed` | Generation part of the emissions from grid losses, per kWh consumed at the point of use: `operational_kg_co2e_per_kwh` × S / (100 − S), with S = `td_loss_pct_of_supply`. See [Grid losses](#grid-losses) |
| `td_loss_upstream_kg_co2e_per_kwh_consumed` | Upstream part: the fuel supply chain of the electricity that is lost, `upstream_kg_co2e_per_kwh` × S / (100 − S) |
| `td_loss_total_kg_co2e_per_kwh_consumed` | The two parts added together. This is the grid-loss figure for Scope 3 category 3 |
| `td_loss_rate_pct_latest_wb`, `td_loss_rate_latest_year_wb` | The World Bank's latest reported loss rate for the country, and its year |
| `fossil_share_pct`, `coal_share_pct`, `gas_share_pct`, `oil_share_pct`, `bio_share_pct`, `geothermal_share_pct` | Share of generation by source (Ember). Oil means oil and other fossil fuels |
| `coal_rate_g`, `gas_rate_g`, `oil_rate_g` | Fleet emission rate used for each fuel, g CO2e per kWh |
| `geothermal_rate_g`, `geothermal_rate_basis` | Reservoir-gas rate used, and whether it is a national figure (ISO3 code) or the ESMAP global average (`default`) |
| `rate_basis` | Where each rate came from: `eurostat` = measured from Eurostat energy balances, `oil_shale_eurostat` = measured oil shale, `gem` = this country's plants (Global Energy Monitor), `us_default` = US fleet rate, `oil_shale` = published oil shale measurement |
| `measured_rate_years` | The year each measured (Eurostat) fuel rate was taken from, written `coal:2024 gas:2024 oil:2023`. Blank where no rate is measured. See [Method](#method), step 2 |
| `chp_capacity_share_pct` | Combined heat-and-power share of fossil capacity (Global Energy Monitor) |
| `flags` | `chp_not_allocated` (only where rates are not measured), `geothermal_default_rate`, `geothermal_dated_rate`, `us_fleet_default_used`, `other_renewables_not_modelled` |
| `official_kg_per_kwh`, `official_gas`, `official_source` | Government grid factor for this country and year, where one exists |
| `boundary`, `method`, `licence` | Stated in words on every row. `licence` names the exception on rows whose government figure is not openly licensed |
| `net_imports_pct_of_demand` | Net electricity imports as a share of demand (Ember); negative = net exporter. See [Imports and exports](#imports-and-exports) |
| `warnings` | `near_zero_factor_net_importer`: the factor is under 0.01 while net imports are above zero. `high_net_imports`: net imports are 25% of demand or more, whatever the factor. `net_import_data_missing`: there is no net import figure, so neither test can be made. A row can carry the first two together, joined with `;`. See [Imports and exports](#imports-and-exports). Does not change `uncertainty_pct` |
| `estimate_sources` | Every input behind this row's estimate, each with its licence |
| `official_terms`, `official_reuse` | The government publisher's reuse terms, and `open` (reuse with credit allowed) or `cite_only` (quoted for comparison, not covered by this dataset's licence) |

## Method

**Operational factor = Σ (share of generation by fuel × that country's fleet emission rate for the fuel) ÷ total generation.**

1. **Generation by fuel**: [Ember yearly electricity data](https://ember-energy.org/data/yearly-electricity-data/), release file of 1 December 2026 (CC BY 4.0).
2. **Measured rates, 36 European countries** (26 EU members, Norway, Türkiye, Georgia, Moldova, Ukraine, Serbia, Bosnia and Herzegovina, Montenegro, North Macedonia and Kosovo): [Eurostat energy balances](https://ec.europa.eu/eurostat/web/energy/database) (CC BY 4.0, release of 17 December 2026) give the fuel burnt in power and heat-and-power plants (`nrg_bal_c`, TJ by fuel) and the electricity and heat they produced (`nrg_bal_peh`). CO2 = fuel × the factors printed in [EU Regulation 2018/2066, Annex VI](https://eur-lex.europa.eu/eli/reg_impl/2018/2066/oj); heat-and-power plants are split between electricity and heat by the GHG Protocol's efficiency method (reference efficiencies 35% and 80%); methane and nitrous oxide are added with eGRID's measured CO2e/CO2 ratio for the fuel. Coal, gas, oil and Estonia's oil shale are measured this way wherever Eurostat's figures give a usable rate. A year gives none where the fuel produced under 0.1 TWh of electricity, where its electricity-only plants (if they produced at least 0.1 TWh) work out at an efficiency outside 20–65%, or where the rate falls outside 200–1,600 g CO2 per kWh; we treat the last two as reporting gaps. Eurostat's figures are read for 2000 to 2024. Each row takes the nearest year within two that gives a rate, tried in this order: its own year, one year earlier, one later, two earlier, two later (so 2025 uses 2024). `measured_rate_years` names the year used for each fuel: the row's own year for 2,119 of the 2,268 measured fuel rates, an earlier year for 129 (76 of them rows for 2025) and a later year for 20, which are listed in [DEFINITIONS.md](DEFINITIONS.md). The 36 countries are those measured in their latest year. Three more have measured rates in earlier years only: Albania (rows to 2006), Luxembourg (to 2023) and the United Kingdom (to 2021).
3. **Modelled coal, elsewhere**: the US coal fleet rate measured in [US EPA eGRID2023](https://www.epa.gov/egrid) (1,018 g CO2e/kWh, largely from continuous emission monitors), scaled for each country by the generation-weighted heat rate and coal emission factor of its units in Global Energy Monitor's [Global Coal Plant Tracker](https://globalenergymonitor.org/projects/global-coal-plant-tracker/) (July 2026), against the same calculation for the US fleet.
4. **Modelled gas and oil, elsewhere**: each country's capacity by technology (combined cycle, gas turbine, steam turbine, engine) from the [Global Oil and Gas Plant Tracker](https://globalenergymonitor.org/projects/global-oil-gas-plant-tracker/) (August 2026), times eGRID's measured US rate for each technology at electricity-only plants, weighted by how much each technology typically runs.
5. **Oil shale outside Estonia**: Jordan's Attarat plant (from 2023) uses 1,010 g CO2/kWh, measured in full-scale tests of Estonian oil shale boilers ([Plamus et al. 2011](https://doi.org/10.3176/oil.2011.1S.04)).
6. **Bioenergy**: methane and nitrous oxide only, from eGRID biomass plants. Biogenic CO2 is reported outside the scopes under the GHG Protocol.
7. **Geothermal**: CO2 released from the reservoir fluid. New Zealand 53.5 g CO2e/kWh (national greenhouse gas inventory, category 1.B.2.d, 2024), United States 27.5 g (eGRID2023, 63 plants), Iceland 36, Italy 330 and Türkiye 1,050 g ([ESMAP 2016](https://doi.org/10.1596/24691)), and ESMAP's global average of 122 g for the 14 other countries with geothermal plants.
8. **Past years**: measured rates use each year's Eurostat figures; modelled fleets are rebuilt from unit start and retirement years.
9. **Upstream**: combustion emissions × the well-to-tank ratio for each fuel in the [UK Government GHG Conversion Factors 2026](https://www.gov.uk/government/collections/government-conversion-factors-for-company-reporting).

IPCC default emission factors were not taken from the IPCC tables, because their terms do not allow redistribution. The fuel factors come from the EU Regulation, which prints the same values and may be reused freely. Every input carries an open licence.

## Gases and warming potentials

Each row gives CO2, methane (CH4) and nitrous oxide (N2O) separately, and CO2e on both AR5 and AR6 100-year warming potentials:

| | CH4 | N2O |
|---|---|---|
| AR5 (`operational_kg_co2e_per_kwh`) | 28 | 265 |
| AR6 (`operational_kg_co2e_ar6_per_kwh`) | 29.8 fossil, 27.0 from biomass plants | 273 |

CO2 is measured or modelled for each country as the method describes. CH4 and N2O come from eGRID's measured US rates for each fuel, in proportion to that fuel's emissions, and from eGRID's biomass plants. They are therefore modelled outside the United States, but they are small: 0.7% of CO2e at coal plants, 0.4% at oil and 0.1% at gas. They weigh more only where biomass plants supply much of the power. Because of that, in the latest year the choice between AR5 and AR6 moves no country's factor by more than 0.1%. Geothermal reservoir gas is counted as CO2. Upstream figures stay on the UK government's AR5 basis.

## Imports and exports

The factor is generation-based: what a country's power plants emit, divided by the electricity they generate. Electricity bought from neighbours is not counted in the importer's figure, and electricity sold abroad stays in the exporter's. eGRID, Ember and most national inventories draw the line the same way.

Where trade is large, what consumers draw can differ from what the country's plants generate. `net_imports_pct_of_demand` shows by how much. In the latest year, 25 countries imported more than a fifth of the electricity they used, among them Luxembourg (74%), Moldova (44%), Malta (32%), Estonia (31%), Lithuania (29%), Croatia (27%) and Hong Kong (23%). Six exported more than a fifth of their demand, among them Laos, Paraguay and Sweden. For these, check whether the government publishes a factor that counts imports, and say which basis you used.

A low factor does not mean the electricity used is low in emissions. The `warnings` column marks two cases, each worked out from the factor and `net_imports_pct_of_demand` as published, and a third where neither test can be made.

`near_zero_factor_net_importer`: the factor is under 0.01 kg CO2e per kWh while net imports are above zero. It marks 106 country-years in 11 countries: Albania, Bhutan, Burundi, Congo, Congo (DRC), Lesotho, Namibia, Nepal, Norway, Tajikistan and Zambia. Lesotho's 2024 factor is 0 with net imports at 91.2% of demand, and the 2024 factor of Congo (DRC) is 0.00001 with 9.6%. With a factor this close to zero, the imported share can carry more emissions than the country's own plants do. The line is 0.01 and not exactly 0 because a factor of 0.00001 misleads as much as 0, and a country that runs almost wholly on hydropower would otherwise gain and lose the warning from one year to the next on its last digit.

`high_net_imports`: net imports are 25% of demand or more, whatever the factor. It marks 467 country-years in 32 countries, 20 of them in their latest year. Luxembourg's 2025 factor is 0.04748 with net imports at 73.7% of demand. The warning does not say the factor is too low. Botswana's 2024 factor is 1.04818 with 26.2%, and the electricity it buys may be cleaner or dirtier than its own.

`net_import_data_missing`: there is no net import figure for the row, so neither test above can be made. It marks 61 country-years in 13 countries and territories: 2011 to 2023 for French Guiana, Guadeloupe, Martinique and Reunion, and 2023 for Oman, Papua New Guinea, Puerto Rico, Qatar, Saint Kitts and Nevis, Saint Lucia, Saint Vincent and the Grenadines, Samoa and The Philippines. It is on the latest row of 4 of the 13: French Guiana, Guadeloupe, Martinique and Reunion. In all of these rows Ember publishes a demand figure equal to generation and no net import line; we leave the share blank and do not read that as zero. The warning means not known. It does not say that the country imports electricity.

In all, 528 country-years carry one or both of the first two warnings (45 carry both), and 61 others carry the third. A blank means both tests were made and neither line was crossed. In every case the factor is right for what the country's own plants emit and says nothing about the imported share. The 0.01 and 25% lines are ours, not a standard's; `net_imports_pct_of_demand` is published beside the warning for anyone who needs a different line.

We do not publish a consumption-based variant. It needs bilateral trade flows, each trading partner's own factor and a rule for electricity that is passed straight through, and no single standard settles those choices. In the government comparison, Ireland's factor divides by electricity available for consumption, so we restate it on generation before comparing; Austria's and Norway's count imports (Austria's at the exporting countries' factors) and are listed but not scored.

## Grid losses

The World Bank reports transmission and distribution losses as a share of the country's own generation ("a share of the total output", indicator EG.ELC.LOSS.ZS, from IEA statistics). Two steps turn that into a figure per kWh consumed.

1. **Share of the electricity the grid carries.** A net importer's grid also carries the imports, so the losses, L × generation, are divided by generation + net imports (Ember's figures for the loss rate's year). This is `td_loss_pct_of_supply`. For exporters and countries that do not trade it equals the World Bank rate. Without this step, import-dependent grids look absurd: Benin's 2024 rate is 60.9% of its own generation, but with half its demand imported its losses are 29.2% of what the grid carries.
2. **Per kWh consumed.** If a share S of what the grid carries is lost, delivering 1 kWh takes 1 / (1 − S) kWh, so the losses per kWh consumed are S / (1 − S) kWh, not S. With S in percent:

```
td_loss_kg_co2e_per_kwh_consumed          = operational_kg_co2e_per_kwh × S / (100 − S)
td_loss_upstream_kg_co2e_per_kwh_consumed = upstream_kg_co2e_per_kwh    × S / (100 − S)
td_loss_total_kg_co2e_per_kwh_consumed    = the two added together
```

The lost electricity was generated, and fuel was extracted, processed and transported to generate it, so losses carry both parts. The GHG Protocol's Scope 3 guidance values them the same way: its formula 3.3 multiplies the electricity lost by the life-cycle factor, which in category 3 is generation plus the upstream fuel chain. The two parts are kept in separate columns so the upstream part can be restated when the upstream method changes.

For Spain in 2025 (a net exporter, so S = L = 7.81%): generation part 0.1082 × 7.81 / 92.19 = 0.00917; upstream part 0.01976 × 7.81 / 92.19 = 0.00167; total 0.01084 kg CO2e per kWh consumed. Multiply metered consumption by the total and report it under Scope 3 category 3. Formula 3.3 itself multiplies consumption by the loss rate; S / (100 − S) is the same idea for a rate measured against what enters the grid when consumption is measured at the meter. If the standard you report under prescribes another loss method, use that.

Each row takes the loss rate for its own year. The World Bank's figures usually lag a year, so where its latest year is earlier than the row's, the latest earlier year is used (up to three years back) and named in `td_loss_rate_year_wb`. The losses are valued at the country's own operational factor, including the share that is imported electricity.

The World Bank's losses include pilferage (electricity taken without being metered); it does not say how much of each country's figure that is. The GHG Protocol's Scope 2 Guidance notes that companies are not required to account for line losses from unauthorised connections or theft. Where losses are very high, such as Iraq (about 59% in 2024) and the Republic of the Congo (about 51%), the figure per kWh consumed is large; check it against your utility's or regulator's technical loss figure before you report it.

The validation uses the same World Bank rates, for each government factor's own year, when it takes grid losses out of factors that count them.

**Net trade only.** Step 1 uses net imports for the year. A grid that imports and exports large amounts in the same year carries more electricity than generation plus net imports, so its share S is overstated; exporters keep the World Bank rate unchanged. Gross flows are not used yet.

**Countries with no figure.** The World Bank has no loss rate for 61 of the 209 countries and territories, mostly small grids, and also Taiwan, Puerto Rico and Kosovo, and in the latest year 62 have none. Their loss columns are blank, never zero. We tested the US Energy Information Administration's international statistics as a fallback. Across 3,668 country-years that both sources cover, the two agree closely (median difference 0.14 percentage points). For grids under 2 TWh a year, which is most of the missing ones, only 73% of the figures since 2020 are within a quarter of the World Bank's, some are implausibly low (0.3% for the Cayman Islands), and for 16 of the 62 the rate is the same three years running. We have not added it. `scripts/eia_loss_test.py` reruns the test. For these countries use the utility's or regulator's loss figure.

## Accuracy

**Against government factors.** We compared the estimate with all 24 national government grid factors in the GreenCalculus database, after putting each on the same boundary where the publisher says how: grid losses taken out, imports taken out of the denominator, CO2 compared with CO2. For the United Kingdom we used the government's own figure for UK generation, which leaves out imports. For the **13 that compare like for like**:

| Median gap | Mean gap | 80% within | Largest | Average lean |
|---|---|---|---|---|
| 3.1% | 4.4% | 9.0% | 11.4% (Canada) | −0.5% |

Spain's government factor (0.107) is within 1.1% of our measured figure. Nine factors use a boundary that cannot be converted (imports at exporters' factors, consumption basis, heat allocation in CHP plants) and are listed but not scored. Two below 0.05 kg/kWh are compared in grams. The United States is left out because the plant rates come from eGRID; eGRID's 2023 national average is 0.350 and the method gives 0.343.

**Against the European Environment Agency.** The EEA publishes an emission intensity of electricity for each EU country. It counts main power producers only, divides by gross output and splits heat-and-power plants its own way, so this comparison is shown, not scored. For 2023, across 23 countries above 60 g/kWh, the median gap is **12.6%** (80% within 21.0%) and our figures lean 6.9% lower, mostly in gas-heavy grids with small fossil shares such as Belgium and Lithuania, where a few grams make a large percentage. For 2010 the median gap is **9.2%**. All 13 like-for-like government factors and 16 of the 23 EEA figures fall inside the range each row gives.

**How the ranges are set.** ±17% where nothing is flagged: 80% of the 35 unflagged comparisons (government and EEA) fall within 16.2%. ±20% where a fuel has no plant data or a geothermal rate predates 2020; ±30% for heat-and-power fleets we cannot measure and for countries that rely on the global geothermal average.

## Which factor to use

- **The government publishes a grid factor**: use it for location-based Scope 2. Use this dataset beside it to compare countries.
- **No government factor**: use the operational estimate, cite the version and the DOI, give its range, and say it is an estimate.
- **Comparing countries on one basis**, for example ranking sites or modelling a move: use the operational estimate everywhere.
- **Scope 3 category 3**: use `upstream_kg_co2e_per_kwh` for the fuel supply chain of the electricity you consume and `td_loss_total_kg_co2e_per_kwh_consumed` for grid losses. Keep both out of the Scope 2 line.
- **Market-based Scope 2**: use supplier factors, certificates or a residual mix, not a grid average.

## Worked example notebook

[`notebooks/grid-emission-factors-scope-2-guide.ipynb`](notebooks/grid-emission-factors-scope-2-guide.ipynb) works through a one-line country lookup, a Scope 2 calculation for a company with sites in five countries (with low and high bounds and Scope 3 category 3 kept apart), a world map, trends since 2000, what drives each figure, both accuracy checks and the life-cycle comparison. [Run it on Kaggle](https://www.kaggle.com/code/greencalculus/grid-emission-factors-by-country-scope-2-guide) with nothing to install, or locally from a clone with `GRIDOP_DIR=data`. `notebooks/build_notebook.py` writes the notebook from source.

## Rebuild it yourself

```bash
pip install openpyxl
# Download the inputs listed in inputs/sources.json into raw/ (or point GRIDOP_RAW at them):
#   Ember yearly electricity data (global CSV), eGRID2023 rev2 metric workbook,
#   GEM Global Coal Plant Tracker (July 2026) and Global Oil and Gas Plant Tracker (August 2026)
python3 scripts/step2c_eurostat.py # optional: rebuilds inputs/eurostat_rates.json from inputs/eurostat/
python3 scripts/build_dataset.py   # writes data/grid-operational-estimates-1.4.3.csv
python3 scripts/validate.py        # writes both validation CSVs and prints the accuracy figures
python3 scripts/datapackage.py     # writes each file's size and SHA-256 into datapackage.json (--check only compares)
python3 scripts/release_check.py   # recomputes the factor, gas, upstream and loss columns from the published ones and the README figures that come from the data
```

With the input files named in `inputs/sources.json`, the output matches the published CSVs byte for byte. Global Energy Monitor's plant-level files are not redistributed here; download them from Global Energy Monitor, free, under CC BY 4.0. `inputs/` holds what the scripts read beyond those downloads: Eurostat's ten energy balance files and the measured rates built from them, the EU fuel factor table, geothermal rates with their sources, the EEA comparison figures, the World Bank loss rates and the 24 government factors used for validation.

## Known limits

- **Outside Europe, plant efficiency is modelled.** The coal tracker sets each unit's efficiency from its technology and size, and gas and oil rates use US plants of each technology. Bulgaria shows the size of the effect: its modelled coal rate was 1,195 g/kWh, the measured one is 1,087 g, close to the 1,100–1,130 g per gross kWh reported by Maritsa East 2 for 2022–2024 ([doi:10.3390/engproc2026122018](https://doi.org/10.3390/engproc2026122018)).
- **Malaysia** likely leans low: the modelled coal rate is 899 g/kWh, while the Energy Commission's Peninsular factor (0.74) implies about 1,040 g. Use the Commission's factor for your grid.
- **Heat-and-power plants outside Europe.** Without measured figures to split them, all of their fuel is counted against electricity; countries where they are over 30% of fossil capacity are flagged, usually lean high and carry ±30%.
- **Gas-heavy European grids** sit well below the EEA's figure (Belgium −38%, Lithuania −42%); the EEA's main-producer boundary and heat split account for much of it, but where our gap is outside the row's range, use the EEA's figure.
- **Geothermal.** Only New Zealand and the United States have a current national rate. Iceland, Italy and Türkiye use 2013–2014 survey averages; other countries use a global average that single plants exceed or undercut widely.
- **Upstream ratios** are UK supply-chain ratios applied worldwide.
- **Grid losses** use net trade, not gross flows, and are blank for countries the World Bank does not cover. See [Grid losses](#grid-losses).

## Sources and licences

| Source | Used for | Licence |
|---|---|---|
| Ember, Yearly Electricity Data (1 Dec 2026) | Generation by fuel, life-cycle reference | CC BY 4.0 |
| Eurostat, energy balances nrg_bal_c and nrg_bal_peh (17 Dec 2026) | Measured fleet rates, 36 European countries | CC BY 4.0 |
| European Commission, Implementing Regulation (EU) 2018/2066, Annex VI | Fuel emission factors for the measured rates | EU legislation, free reuse |
| US EPA, eGRID2023 rev2 | Measured US fleet and technology rates, US geothermal | Public domain |
| Global Energy Monitor, Global Coal Plant Tracker (July 2026) | Coal fleet heat rates and fuel factors | CC BY 4.0 |
| Global Energy Monitor, Global Oil and Gas Plant Tracker (August 2026) | Gas and oil technology mix, CHP share | CC BY 4.0 |
| UK DESNZ, GHG Conversion Factors 2026 | Upstream ratios; UK comparison | Open Government Licence v3.0 |
| World Bank, EG.ELC.LOSS.ZS | Transmission and distribution losses | CC BY 4.0 |
| NZ Ministry for the Environment, Greenhouse Gas Inventory 1990–2024 | New Zealand geothermal rate | CC BY 4.0 |
| Fridriksson et al. (2016), ESMAP Technical Report 009/16, doi:10.1596/24691 | Geothermal rates | CC BY 3.0 IGO |
| Plamus et al. (2011), Oil Shale 28(1S), doi:10.3176/oil.2011.1S.04 | Jordan's oil shale rate (one value cited) | Cited as a fact |
| European Environment Agency, GHG emission intensity of electricity generation | Second accuracy check only | CC BY 4.0 |

Only country-level figures are published. No plant-level records are redistributed. Each row lists the inputs behind its estimate, with their licences, in `estimate_sources`.

**Government figures.** The `official_*` columns quote each government's grid factor beside the estimate, with its source, for comparison. They keep their publishers' terms, given in `official_terms`, and are not covered by this dataset's licence. Eleven publishers allow reuse with credit (`official_reuse` = `open`): Australia, Canada, Finland, France, Germany, Japan, the Netherlands, Singapore, South Korea, Taiwan and the United Kingdom. For the other 13 we found no open licence (`cite_only`): cite the publisher, and get the figure from them before republishing it. Terms for every publisher we read are at https://greencalculus.com/guides/emission-factor-licences/

## How to cite

> GreenCalculus (2026). *Operational Grid Emission Factors by Country, 2000–2025* (Version 1.4.3) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25444050

```bibtex
@dataset{greencalculus_gridop_2026,
  author    = {Say, Jeremiah and {GreenCalculus}},
  title     = {Operational Grid Emission Factors by Country, 2000--2025},
  year      = {2026},
  version   = {1.4.3},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25444050},
  url       = {https://doi.org/10.5281/zenodo.25444050}
}
```

Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), except the government figures in the `official_*` columns, which keep their publishers' terms (see above). Use it, change it, build paid products on it; credit "GreenCalculus operational grid emission factors" with the DOI or a link to the method page.

## Updates

A weekly check compares the inputs with what Ember, Eurostat and Global Energy Monitor publish. When any of them changes, the release is rebuilt, both checks are run again, and a rebuild that compares worse with the government factors is held for review. New Zealand's inventory is re-read each April and the EEA comparison each December. Every release is a new version under the same concept DOI, and earlier versions stay downloadable so past reports can be reproduced.

**1.4.3 (23 December 2026).** Import warnings and measured-rate years added after review by Be Green My Friend (BGMF). Two columns that make existing figures easier to read. `warnings` marks 106 country-years where the factor is under 0.01 while net imports are above zero, and 467 where net imports are 25% of demand or more, and 61 that have no net import figure (see [Imports and exports](#imports-and-exports)). `measured_rate_years` gives the year each measured European fuel rate was taken from: 149 of the 2,268 come from another year than the row's, 20 of them a later one. No existing figure changed.

**1.4.2 (23 December 2026).** Upstream emissions in grid losses. Up to 1.4.1, `td_loss_kg_co2e_per_kwh_consumed` valued the lost electricity at the operational factor only. The GHG Protocol's Scope 3 guidance (formula 3.3) values losses at the life-cycle factor, so two columns are added: `td_loss_upstream_kg_co2e_per_kwh_consumed` and `td_loss_total_kg_co2e_per_kwh_consumed`. Use the total for Scope 3 category 3. For Spain in 2025 it is 0.01084 against 0.00917 for the generation part alone; across countries the upstream part adds a median of 18%. No existing value changed. New in the repository: `DEFINITIONS.md`, which gives each column's formula and the source or standard it follows; `scripts/release_check.py`, which on every push recomputes the factor, gas, upstream and loss columns from the published ones and the figures this README takes from the data files; and `RELEASE-CHECKLIST.md`.

**1.4.1 (21 December 2026).** Grid losses by year. 1.4.0's `td_loss_rate_pct_latest_wb` held one five-year average per country (2019–2023 or 2020–2024) although its description said "latest year"; it now holds the latest year, and new columns give the rate for each row's year, its year, the share of the electricity the grid carries (the World Bank rate is a share of the country's own generation, which overstates losses in import-dependent grids) and the emissions from losses per kWh consumed, read from the World Bank series updated on 16 December 2026. 1.4.0's `datapackage.json` also declared the sizes and checksums of the 1.3.0 files; they are now computed by `scripts/datapackage.py`, and a check on every push fails if they differ from the files. Operational, upstream, gas and AR6 values are unchanged. In the validation, losses are now taken out at the rate for the government factor's own year, and for Ireland as a share of its own generation: Canada moves from 11.2% to 11.4%, South Korea from −0.1% to −0.6% and Ireland from −1.1% to −2.8%; the median (3.1%) and 80th percentile (9.0%) are unchanged.

The same figures are in the GreenCalculus API, with no key needed to read them: `https://api.greencalculus.com/v1/factors?section=grid_operational` (keys `grid.<iso3>.electricity.operational_estimate` and `grid.<iso3>.electricity.upstream_estimate`). Get started in one minute: https://greencalculus.com/developers/?ref=github

## Acknowledgement

Reviewed by Be Green My Friend (BGMF), methodological reviewer and early implementation partner for this dataset. BGMF's review led to the corrected grid-loss formula in version 1.4.1, the upstream part of grid losses in version 1.4.2, and the import warnings and measured-rate years in version 1.4.3. The review represents a technical and methodological review from an implementation perspective. It does not constitute certification or independent assurance of the dataset, and any remaining errors are the responsibility of GreenCalculus.

## Related

- [Grid electricity emission factors by country: every government factor, with sources](https://greencalculus.com/data/grid-electricity-emission-factors/) ([DOI 10.5281/zenodo.20612874](https://doi.org/10.5281/zenodo.20612874))
- [Scope 2 electricity methodology](https://greencalculus.com/methodology/scope-2-electricity/)
- [All GreenCalculus open data](https://greencalculus.com/data/)

Built by [GreenCalculus](https://greencalculus.com/), which publishes sourced emission factors, calculators and methods for greenhouse gas accounting. Every factor in its database carries the publisher, document and cell it came from. Dataset author: Jeremiah Say ([ORCID 0009-0009-2025-7691](https://orcid.org/0009-0009-2025-7691)).
