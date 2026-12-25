# Definitions

For every column: what it holds, the source or standard that fixes its definition, and the check in `scripts/release_check.py` that enforces it. A column is not released without a row here, and `release_check.py` fails if one is missing.

The point of this file is the middle column. A figure can be computed without error and still be the wrong figure, because the source measures something else than its label suggests or the standard asks for something more. Each row therefore says what the source or standard states, in its own terms, and where.

Standards and sources referred to below:

- **Scope 2 Guidance**: GHG Protocol Scope 2 Guidance (2015). Chapter 4: both Scope 2 methods "use generation-only emission factors"; "the emission factors do not include T&D losses or upstream life-cycle emissions", which are reported in Scope 3 category 3. Appendix B: category 3 covers upstream fuel emissions "as well as the energy consumed (e.g. 'lost') during transmission and distribution"; a note adds that companies "are not required to account for line losses due to unauthorized connections or energy theft".
- **Scope 3 guidance**: GHG Protocol Technical Guidance for Calculating Scope 3 Emissions, chapter 3 (category 3). Activity B, upstream emissions of purchased electricity: "life cycle emission factors that exclude emissions from combustion". Activity C, T&D losses: "the lifecycle emissions of electricity ... that is consumed (i.e., lost) in a T&D system"; formula 3.3 is electricity consumed × electricity life cycle emission factor × T&D loss rate.
- **World Bank loss rate**: indicator EG.ELC.LOSS.ZS, "Electric power transmission and distribution losses (% of output)". Its note: losses "include losses in transmission between sources of supply and points of distribution and in the distribution to consumers, including pilferage. The losses are expressed as a share of the total output." Source: IEA energy statistics.
- **Ember**: Yearly Electricity Data, release of 1 December 2026. In that file Demand equals Total generation plus Net imports in every country-year that has all three (5,556 of 5,556).
- **IPCC warming potentials**, 100-year: AR5 (WG1, chapter 8, without climate-carbon feedback) CH4 28, N2O 265. AR6 (WG1, table 7.15) CH4 29.8 fossil and 27.0 non-fossil, N2O 273.

Read on 22 December 2026 for this file: both GHG Protocol documents, the World Bank indicator note, the Ember identity.

## `grid-operational-estimates`

| Column | Holds | Definition comes from | Check |
|---|---|---|---|
| `iso3`, `country`, `year` | ISO 3166-1 alpha-3 code, Ember's name for the country, data year | Ember | rows: one per country and year |
| `operational_kg_co2e_per_kwh` | Σ over fuels of (generation × fleet rate), plus geothermal reservoir gas, ÷ total generation. kg CO2e per kWh generated, AR5 | Scope 2 Guidance, chapter 4: generation-only, no losses, no upstream | mix: shares × plant rates; gases: AR5 |
| `operational_kg_co2_per_kwh` | The same, CO2 only | For comparison with governments that count CO2 alone | gases: AR5 |
| `operational_g_ch4_per_kwh`, `operational_g_n2o_per_kwh` | Methane and nitrous oxide, grams per kWh generated, from eGRID's measured shares per fuel and its biomass plants | eGRID2023 | gases: AR5 |
| `operational_kg_co2e_ar6_per_kwh` | The operational factor with AR6 potentials; CH4 at 29.8 for fossil plants and 27.0 for biomass plants | IPCC AR6 | gases: AR6 bounds |
| `uncertainty_pct` | 17 with no flag; 30 with `chp_not_allocated` or `geothermal_default_rate`; 20 with any other flag | Set from the two accuracy checks (README, Accuracy) | range |
| `upstream_kg_co2e_per_kwh` | Σ over fossil fuels of (generation × fleet rate × UK well-to-tank ratio), plus biomass supply chain, ÷ total generation. Per kWh generated | Scope 3 guidance, activity B: life-cycle factor excluding combustion. Extraction, production and transport of fuels; not plant construction | upstream |
| `lifecycle_ember_kg_co2e_per_kwh` | Ember's own life-cycle intensity, copied for reference. Not used in any other column | Ember | README table of 20 economies |
| `td_loss_rate_pct_latest_wb`, `td_loss_rate_latest_year_wb` | The World Bank's most recent loss rate for the country, and its year | World Bank loss rate: share of the country's total output | losses: World Bank figure for the year named |
| `fossil_share_pct`, `coal_share_pct`, `gas_share_pct`, `oil_share_pct`, `bio_share_pct`, `geothermal_share_pct` | Share of generation by source. Oil is Ember's "Other fossil". Geothermal is Ember's "Other renewables" in countries with geothermal plants | Ember | mix |
| `coal_rate_g`, `gas_rate_g`, `oil_rate_g` | Fleet emission rate used for the fuel, g CO2e per kWh | README, Method | mix |
| `geothermal_rate_g`, `geothermal_rate_basis` | Reservoir-gas rate and whether it is national or the global average | README, Method, step 7 | mix |
| `rate_basis` | Where each fuel's rate came from | README, Columns | none: text |
| `chp_capacity_share_pct` | Combined heat-and-power share of fossil capacity | Global Energy Monitor | none: input copied |
| `flags` | Conditions that widen the range | README, Columns | range |
| `official_kg_per_kwh`, `official_gas`, `official_source` | The government's grid factor for this country and year, as published, on the government's own boundary | Each publisher; boundaries differ and are listed in `validation` | government figures |
| `boundary`, `method`, `licence` | Stated in words on every row | This dataset | method; government figures |
| `net_imports_pct_of_demand` | Net imports ÷ demand × 100, same year. Negative for net exporters. Net, not gross flows. Blank where Ember gives no net import line | Ember: demand = generation + net imports | losses: share of supply |
| `estimate_sources` | Every input behind the row, with its licence | `inputs/sources.json` | none: text |
| `official_terms`, `official_reuse` | The publisher's reuse terms, and `open` or `cite_only` | `inputs/official_licences.json` | government figures |
| `td_loss_rate_pct_wb`, `td_loss_rate_year_wb` | World Bank loss rate for the row's year, or the latest earlier year up to three back, and the year used. Never a later year | World Bank loss rate: share of the country's total output, pilferage included | losses: World Bank figure for the year named |
| `td_loss_pct_of_supply` | S. Losses as a share of what the grid carries: rate × generation ÷ max(generation, demand), with Ember's figures for the loss rate's year. Equal to the World Bank rate unless the country is a net importer | Follows from the World Bank definition: the rate is a share of own output, but a net importer's grid also carries its imports | losses: share of supply |
| `td_loss_kg_co2e_per_kwh_consumed` | Generation part of loss emissions per kWh consumed: `operational_kg_co2e_per_kwh` × S ÷ (100 − S) | Delivering 1 kWh takes 1 ÷ (1 − S) kWh. One of the two parts of the Scope 3 guidance's life-cycle factor | losses, generation part |
| `td_loss_upstream_kg_co2e_per_kwh_consumed` | Upstream part: `upstream_kg_co2e_per_kwh` × S ÷ (100 − S) | The other part of the life-cycle factor in formula 3.3 | losses, upstream part |
| `td_loss_total_kg_co2e_per_kwh_consumed` | The two parts added, digit for digit. The grid-loss figure for Scope 3 category 3 | Scope 3 guidance, activity C and formula 3.3: lost electricity valued at the life-cycle factor | losses, total; worked cases |
| `measured_rate_years` | For each fuel whose entry in `rate_basis` is `eurostat` or `oil_shale_eurostat`, the year of the Eurostat energy balance its rate was measured from, written `coal:2024 gas:2024 oil:2023`. It is the row's own year where that year gives a usable rate (README, Method, step 2: at least 0.1 TWh from the fuel, efficiency and rate inside the stated limits); otherwise the nearest year within two that does, tried in the order one year earlier, one later, two earlier, two later. It can be a later year than the row's: see Known gaps. Blank where no rate is measured | README, Method, step 2; `es_rate` in `scripts/build_dataset.py` | measured rate years |
| `warnings` | `near_zero_factor_net_importer` where `operational_kg_co2e_per_kwh` is under 0.01 and `net_imports_pct_of_demand` is above 0. `high_net_imports` where `net_imports_pct_of_demand` is 25 or more, whatever the factor. Both are worked out from the two columns as published (5 and 1 decimal places). `net_import_data_missing` where `net_imports_pct_of_demand` is blank, so neither test can be made. A row can carry the first two together, joined with `;`; the third stands alone. Blank means both tests were made and neither line was crossed. It does not change `uncertainty_pct` | Scope 2 Guidance: a generation-only factor describes the country's own plants, not the electricity it imports. The 0.01 and 25% lines are ours, not a standard's | warnings |

## `validation`

| Column | Holds | Definition comes from | Check |
|---|---|---|---|
| `iso3`, `year` | Country and the government factor's data year | Each publisher | validation files |
| `official`, `gas`, `official_source` | The government factor as published, the gases it counts, and its source | Each publisher | validation files |
| `comparison`, `note` | How the factor was put on this dataset's boundary, or `flag` where it cannot be, and why | Each publisher's boundary statement | README accuracy figures |
| `official_same_basis` | The government factor restated on a generation basis without losses, where the publisher says how | README, Accuracy | validation files |
| `estimate` | This dataset's figure for that country and year, CO2 or CO2e to match | Main file | validation files |
| `gap_pct` | (estimate − official_same_basis) ÷ official_same_basis × 100. Blank below 0.05 kg/kWh | This dataset | validation files |
| `official_reuse` | `open` or `cite_only` | `inputs/official_licences.json` | none: text |

## `validation-eea`

| Column | Holds | Definition comes from | Check |
|---|---|---|---|
| `iso3`, `year` | EU country; 2023 or 2010 | EEA | validation files |
| `eea_g_co2e_per_kwh` | The EEA's emission intensity of electricity generation. Main producers only, gross output, its own heat split | EEA indicator, read 20 December 2026 | none: input copied |
| `estimate_g` | This dataset's operational factor in grams | Main file | validation files |
| `gap_pct` | (estimate − EEA) ÷ EEA × 100. Blank below 60 g/kWh | This dataset | README accuracy figures |
| `flags`, `uncertainty_pct` | Copied from the main file's row | Main file | validation files |
| `within_range` | `yes` if the gap is inside the row's range | This dataset | validation files |

## Known gaps between a definition and what we publish

- **Loss formula.** Formula 3.3 multiplies consumption by the loss rate. We publish S ÷ (100 − S) because the rate is measured against what enters the grid and consumption is measured at the meter. The difference is small at low loss rates and grows with them; the README says to follow the reporting standard where it prescribes a method.
- **Pilferage.** The World Bank's rate includes it and does not say how much. The Scope 2 Guidance does not require companies to account for it. The loss columns therefore overstate technical losses where theft is large.
- **Gross trade.** S uses net imports. A grid with large imports and exports in the same year carries more than generation plus net imports.
- **Gross or net generation.** We have not established whether the IEA output behind the World Bank rate and Ember's generation are measured at the same point (before or after power plants' own use). S is a ratio of the two only for net importers.
- **Upstream ratios** are UK supply-chain ratios applied to every country, on AR5.
- **Measured rates from a later year.** A loss rate never comes from a later year than its row. A measured fuel rate can. The years are tried in a fixed order (the row's own, one earlier, one later, two earlier, two later) and the first that gives a usable rate is taken. So a later year is used only where neither the row's year nor the year before gives a usable rate; the gap is never more than two years; at the same distance the earlier year comes first; and a rate from one year later is taken before a rate from two years earlier. `measured_rate_years` shows each case as a year after the row's own. The 20 are:
  - Eurostat's figures for the country begin after the row's year: Bosnia and Herzegovina (coal 2012 from 2014, coal 2013 from 2014), Georgia (gas 2011 from 2013, gas 2012 from 2013), Moldova (gas 2008 from 2010, gas 2009 from 2010).
  - The fuel produced under 0.1 TWh in the row's year, too little to measure a rate from: Czechia (oil 2016 from 2017), Moldova (oil 2021 from 2022), North Macedonia (oil 2005 from 2006, gas 2010 from 2012, gas 2011 from 2012, oil 2012 from 2013, oil 2019 from 2021, oil 2020 from 2021), Norway (oil 2009 from 2011, oil 2010 from 2011), Slovenia (oil 2000 from 2001).
  - The row's year gives an efficiency above 65% for electricity-only plants, which we treat as a reporting gap: Norway (gas 2000 from 2001, gas 2005 from 2007, gas 2006 from 2007).

  In each case the other years that were tried fail in the same way, or fall before 2000, where the figures we read begin. For Czechia, 2014 gave a usable oil rate and 2017 was used, as the order above says.
- **Warning lines.** The 0.01 kg and 25% lines behind `warnings` are our own. A row just the other side of either line is not marked, and a net import share that rounds to 0.0 counts as zero; `net_imports_pct_of_demand` is published for anyone who needs a different line. The warnings use net imports, so a country that both imports and exports heavily in one year can go unmarked (see Gross trade). The first two say that the factor leaves out imported electricity, not in which direction or by how much. `net_import_data_missing` means not known: in the rows that carry it Ember publishes a demand figure equal to generation and no net import line, and we leave the share blank and do not read that as zero.
