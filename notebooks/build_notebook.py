"""Builds the Kaggle starter notebook for the operational grid emission factors dataset."""
import nbformat as nbf, sys, os

md = lambda s: nbf.v4.new_markdown_cell(s.strip('\n'))
code = lambda s: nbf.v4.new_code_cell(s.strip('\n'))
C = []

C.append(md(r'''
# Grid emission factors by country: a Scope 2 guide with code

**Which grid emission factor should you use for a country with no government figure, and how much can you trust it?** This notebook answers that with the [Operational Grid Emission Factors by Country](https://www.kaggle.com/datasets/greencalculus/operational-grid-emission-factors-by-country) dataset: 209 countries and territories, from 2000 to 2025 (latest year 2025 or 2024 for most), all calculated with one method and one boundary.

What you will get, all in runnable code:

1. **Look up any country** in one line, with its uncertainty range and where each plant rate came from
2. **A worked Scope 2 calculation** for a company with sites in five countries, with low and high bounds and the Scope 3 category 3 figures kept separate
3. **A world map** and **ranking** of grid carbon intensity
4. **Trends since 2000** and the countries whose grids changed most
5. **What drives each figure**: the fuel mix times each fleet's emission rate
6. **How accurate it is**: checked against government grid factors and the European Environment Agency
7. **Operational vs life-cycle**: why the two disagree and which one belongs in Scope 2

**Boundary.** The operational factor is what power plants emit while they run (fuel combustion plus the gas geothermal plants release), per kWh generated. That is the location-based Scope 2 boundary of the GHG Protocol. Upstream fuel supply (Scope 3 category 3) is a separate column, so it is never double counted.

Method, lookup and accuracy tables: [greencalculus.com/methodology/operational-grid-emission-factors](https://greencalculus.com/methodology/operational-grid-emission-factors/?ref=kaggle-nb) · Citation of record: [doi:10.5281/zenodo.25444050](https://doi.org/10.5281/zenodo.25444050) · Code that rebuilds the data byte for byte: [GitHub](https://github.com/greencalculus/operational-grid-emission-factors)
'''))

C.append(code(r'''
import glob, os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

# Works on Kaggle (files mounted under /kaggle/input) and on a clone of the GitHub repo
# (set GRIDOP_DIR=data; versioned names like grid-operational-estimates-1.3.0.csv are found too)
hits = glob.glob('/kaggle/input/**/grid-operational-estimates*.csv', recursive=True)
DATA = os.path.dirname(hits[0]) if hits else os.environ.get('GRIDOP_DIR', '.')

def load(*stems):
    for stem in stems:
        found = sorted(glob.glob(f'{DATA}/{stem}.csv') + glob.glob(f'{DATA}/{stem}-[0-9]*.csv'))
        if found:
            return pd.read_csv(found[-1])
    raise FileNotFoundError(f'{stems[0]}.csv not found in {DATA}')

df  = load('grid-operational-estimates')
gov = load('validation-government-factors', 'validation')
eea = load('validation-eea')

plt.rcParams.update({'figure.dpi': 110, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.alpha': 0.25, 'font.size': 10})
GREEN, DARK, GREY, RED = '#04BF62', '#1D3215', '#8A8A8A', '#C8553D'

release = df['method'].iloc[0]
latest = df.loc[df.groupby('iso3')['year'].idxmax()].set_index('iso3')
print(f"{release}: {df['iso3'].nunique()} countries, {len(df):,} rows, {df['year'].min()}-{df['year'].max()}")
df.head(3)
'''))

C.append(md(r'''
## 1. Look up any country

`grid_factor()` returns the operational factor with its likely range, the upstream figure, Ember's life-cycle value for comparison, and the source of each fuel's plant rate: `eurostat` means measured from Eurostat's energy statistics, `gem` means modelled from that country's own plants (Global Energy Monitor), `us_default` means the US fleet rate.
'''))

C.append(code(r'''
def grid_factor(country, year=None):
    """Operational grid factor for a country name or ISO3 code; latest year if year is None."""
    c = df[(df['iso3'].str.upper() == country.upper()) | (df['country'].str.lower() == country.lower())]
    if c.empty:
        raise ValueError(f'No country matches {country!r}')
    r = c[c['year'] == (year or c['year'].max())].iloc[0]
    op, u = r['operational_kg_co2e_per_kwh'], r['uncertainty_pct'] / 100
    out = {
        'country': r['country'], 'year': int(r['year']),
        'operational_kg_co2e_per_kwh': round(op, 4),
        'likely_range': (round(op * (1 - u), 4), round(op * (1 + u), 4)),
        'range_pct': int(r['uncertainty_pct']),
        'upstream_kg_co2e_per_kwh (Scope 3.3)': r['upstream_kg_co2e_per_kwh'],
        'grid_losses_pct_of_supply (year)': (f"{r['td_loss_pct_of_supply']:.1f} ({int(r['td_loss_rate_year_wb'])})"
                                             if pd.notna(r['td_loss_pct_of_supply']) else 'none reported'),
        'grid_losses_kg_co2e_per_kwh_consumed (Scope 3.3)': r['td_loss_total_kg_co2e_per_kwh_consumed'],
        'ember_lifecycle_kg_co2e_per_kwh': r['lifecycle_ember_kg_co2e_per_kwh'],
        'plant_rate_sources': r['rate_basis'],
        'flags': r['flags'] if isinstance(r['flags'], str) else '',
        'government_factor': (f"{r['official_kg_per_kwh']} ({r['official_gas']}, {r['official_source']})"
                              if pd.notna(r['official_kg_per_kwh']) else 'none in this dataset'),
    }
    return pd.Series(out)

pd.concat([grid_factor(c) for c in ['Kenya', 'Germany', 'VNM', 'India', 'Brazil']], axis=1).T
'''))

C.append(md(r'''
## 2. A worked Scope 2 calculation for a company in five countries

The decision rule:

* **The government publishes a grid factor:** use it for location-based Scope 2.
* **It does not:** use the operational estimate, cite the release and DOI, and report its range.
* **Upstream and grid losses** go in Scope 3 category 3, never in the Scope 2 line.

The electricity figures below are made up for the example; replace them with your own meter data.
'''))

C.append(code(r'''
sites = pd.DataFrame({
    'site':    ['Nairobi office', 'Berlin office', 'Ho Chi Minh City plant', 'Pune plant', 'Sao Paulo office'],
    'country': ['Kenya', 'Germany', 'Viet Nam', 'India', 'Brazil'],
    'mwh':     [420, 1_150, 6_800, 9_300, 760],
})

rows = []
for s in sites.itertuples():
    f = grid_factor(s.country)
    r = df[(df['country'] == s.country) & (df['year'] == f['year'])].iloc[0]
    use_gov = pd.notna(r['official_kg_per_kwh'])
    factor = r['official_kg_per_kwh'] if use_gov else f['operational_kg_co2e_per_kwh']
    lo, hi = (factor, factor) if use_gov else f['likely_range']
    kwh = s.mwh * 1000
    rows.append({
        'site': s.site, 'country': s.country, 'MWh': s.mwh,
        'factor used': f"{factor:.3f} ({'government, ' + r['official_gas'] if use_gov else 'operational estimate ±' + str(f['range_pct']) + '%'})",
        'Scope 2 tCO2e': kwh * factor / 1000, 'low': kwh * lo / 1000, 'high': kwh * hi / 1000,
        'Scope 3.3 upstream tCO2e': kwh * r['upstream_kg_co2e_per_kwh'] / 1000,
        # S = losses as a share of what the grid carries: delivering 1 kWh takes 1 / (1 - S) kWh, so S / (1 - S) kWh is lost per kWh consumed.
        # The lost electricity carries its generation emissions and its upstream fuel chain (GHG Protocol Scope 3 guidance, formula 3.3).
        'Scope 3.3 grid losses tCO2e': kwh * (factor + r['upstream_kg_co2e_per_kwh']) * r['td_loss_pct_of_supply'] / (100 - r['td_loss_pct_of_supply']) / 1000,
    })
report = pd.DataFrame(rows)
total = report.select_dtypes('number').sum()
print(f"Location-based Scope 2: {total['Scope 2 tCO2e']:,.0f} tCO2e "
      f"(range {total['low']:,.0f} to {total['high']:,.0f}); "
      f"Scope 3.3: {total['Scope 3.3 upstream tCO2e'] + total['Scope 3.3 grid losses tCO2e']:,.0f} tCO2e")
report.round(1)
'''))

C.append(md(r'''
Two things to notice. First, where the government counts CO2 only (India, Brazil), the dataset also has a CO2-only operational figure, `operational_kg_co2_per_kwh`, if you need to compare like with like. Second, the range matters most where a site is large: report the low and high totals beside the central figure, and say which factors are estimates.

Grid losses are the extra electricity generated to deliver each kWh. The World Bank rate is a share of the country's own generation; `td_loss_pct_of_supply` (S) restates it as a share of everything the grid carries, imports included, and each kWh consumed carries S / (1 − S) kWh of losses. The lost electricity is valued at the Scope 2 factor plus its upstream fuel chain. With the operational estimate this is the `td_loss_total_kg_co2e_per_kwh_consumed` column. If your reporting standard prescribes another loss method, use that.
'''))

C.append(md(r'''
## 3. The world map of grid carbon intensity
'''))

C.append(code(r'''
try:
    import plotly.express as px
    m = latest.reset_index()
    fig = px.choropleth(m, locations='iso3', color='operational_kg_co2e_per_kwh',
                        hover_name='country',
                        hover_data={'year': True, 'operational_kg_co2e_per_kwh': ':.3f', 'uncertainty_pct': True,
                                    'coal_share_pct': ':.0f', 'rate_basis': True, 'iso3': False},
                        color_continuous_scale=['#E8F7EE', '#7FD3A4', '#F2C14E', '#E07A3F', '#8E2C1C'],
                        range_color=(0, 1.0),
                        labels={'operational_kg_co2e_per_kwh': 'kg CO2e/kWh'},
                        title=f'Operational grid emission factor, latest year ({release})')
    fig.update_layout(margin=dict(l=0, r=0, t=50, b=0), geo=dict(showframe=False, projection_type='natural earth'))
    fig.show()
except ImportError:
    print('plotly not installed: pip install plotly to see the interactive map')
'''))

C.append(code(r'''
big = latest[latest.index.isin(['CHN','USA','IND','RUS','JPN','BRA','CAN','KOR','DEU','FRA','IRN','SAU','IDN','MEX','GBR',
                                 'TUR','ITA','ESP','AUS','ZAF','VNM','EGY','THA','POL','PAK','NGA','ARG','MYS','PHL','KEN'])]
big = big.sort_values('operational_kg_co2e_per_kwh')
fig, ax = plt.subplots(figsize=(9, 8))
err = big['operational_kg_co2e_per_kwh'] * big['uncertainty_pct'] / 100
colors = [GREEN if 'eurostat' in b else DARK for b in big['rate_basis']]
ax.barh(big['country'], big['operational_kg_co2e_per_kwh'], xerr=err, color=colors, ecolor=GREY, capsize=2)
ax.set_xlabel('kg CO2e per kWh generated (bars: likely range)')
ax.set_title('30 large electricity systems, latest year\n(green = plant rates measured from Eurostat, dark = modelled)', loc='left')
plt.tight_layout(); plt.show()
'''))

C.append(md(r'''
## 4. Trends since 2000
'''))

C.append(code(r'''
show = ['China', 'India', 'United States', 'Germany', 'United Kingdom', 'Japan', 'Poland', 'South Africa', 'Brazil', 'Viet Nam']
fig, ax = plt.subplots(figsize=(10, 5.5))
ends = []
for c in show:
    s = df[df['country'] == c].sort_values('year')
    line, = ax.plot(s['year'], s['operational_kg_co2e_per_kwh'], lw=1.8)
    ends.append([s['operational_kg_co2e_per_kwh'].iloc[-1], c, line.get_color(), s['year'].iloc[-1]])
ends.sort()
for k in range(1, len(ends)):                      # keep end labels at least 0.03 apart
    ends[k][0] = max(ends[k][0], ends[k - 1][0] + 0.03)
for y, c, col, x in ends:
    ax.annotate(c, (x + 0.3, y), fontsize=8, va='center', color=col)
ax.set_xlim(df['year'].min(), df['year'].max() + 4)
ax.set_ylabel('kg CO2e per kWh generated')
ax.set_title('Operational grid emission factor, 2000 onward', loc='left')
plt.tight_layout(); plt.show()
'''))

C.append(code(r'''
# How much has each large grid changed since 2015? (the summary line covers every country with a 2015 factor above 0.05 kg/kWh)
p = df.pivot_table(index='country', columns='year', values='operational_kg_co2e_per_kwh')
last = latest.set_index('country')['operational_kg_co2e_per_kwh']          # each country's latest year
chg = ((last - p[2015]) / p[2015] * 100).dropna()
chg = chg[p[2015].reindex(chg.index) > 0.05]
part = chg.reindex(big['country']).dropna().sort_values()
fig, ax = plt.subplots(figsize=(9, 7.5))
ax.barh(part.index, part.values, color=[GREEN if v < 0 else RED for v in part.values])
ax.axvline(0, color=DARK, lw=1)
ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax.set_title('Change in the operational factor, 2015 to latest year: 30 large systems', loc='left')
plt.tight_layout(); plt.show()
print(f"{(chg < 0).mean():.0%} of {len(chg)} countries have a cleaner grid than in 2015; median change {chg.median():+.0f}%.")
'''))

C.append(md(r'''
Use `grid_factor(country, 2015)` beside `grid_factor(country)` to see what changed for any country, and section 5 to see why.

## 5. What drives each figure

Every row is the generation share of each fuel times that country's fleet emission rate for the fuel. That makes every figure auditable by hand. Here it is for a few countries:
'''))

C.append(code(r'''
def contributions(country):
    r = latest[latest['country'] == country].iloc[0]
    parts = {f: r[f'{f}_share_pct'] / 100 * (r[f'{f}_rate_g'] if pd.notna(r[f'{f}_rate_g']) else 0) / 1000
             for f in ['coal', 'gas', 'oil']}
    parts['geothermal'] = r['geothermal_share_pct'] / 100 * (r['geothermal_rate_g'] if pd.notna(r['geothermal_rate_g']) else 0) / 1000
    parts['bioenergy and rest'] = max(r['operational_kg_co2e_per_kwh'] - sum(parts.values()), 0)
    return pd.Series(parts, name=country)

who = ['South Africa', 'India', 'Poland', 'Germany', 'United States', 'Japan', 'Kenya', 'United Kingdom', 'France']
cont = pd.concat([contributions(c) for c in who], axis=1).T
ax = cont.plot(kind='barh', stacked=True, figsize=(9, 5),
               color=['#3B3B3B', '#E0A458', '#8E5A3C', '#C8553D', '#7FD3A4'])
ax.invert_yaxis(); ax.set_xlabel('kg CO2e per kWh generated')
ax.set_title('Where each kWh\'s emissions come from (share × fleet rate)', loc='left')
ax.legend(frameon=False, ncol=5, loc='lower center', bbox_to_anchor=(0.5, -0.28))
plt.tight_layout(); plt.show()

r = latest[latest['country'] == 'India'].iloc[0]
print(f"India {int(r['year'])}: {r['coal_share_pct']}% coal x {r['coal_rate_g']:.0f} g + {r['gas_share_pct']}% gas x {r['gas_rate_g']:.0f} g "
      f"+ {r['oil_share_pct']}% oil x {r['oil_rate_g']:.0f} g + bioenergy CH4/N2O = {r['operational_kg_co2e_per_kwh']:.3f} kg CO2e/kWh")
'''))

C.append(md(r'''
## 6. How accurate is it?

Two independent checks ship with the data.

**Government grid factors.** Each national factor is put on the same boundary where the publisher says how (grid losses out, imports out of the denominator, CO2 against CO2). Factors that cannot be converted are listed but not scored.
'''))

C.append(code(r'''
scored = gov[gov['comparison'] != 'flag'].copy()
num = scored.dropna(subset=['gap_pct'])
gap = num['gap_pct'].abs()
print(f"{len(gov)} government factors; {len(num)} compared like for like in percent: "
      f"median gap {gap.median():.1f}%, 80% within {gap.quantile(0.8, interpolation='nearest'):.1f}%, largest {gap.max():.1f}%")

fig, ax = plt.subplots(figsize=(6.2, 6))
mx = max(scored['official_same_basis'].max(), scored['estimate'].max()) * 1.1
ax.plot([0, mx], [0, mx], color=GREY, lw=1, ls='--')
ax.fill_between([0, mx], [0, mx * 0.83], [0, mx * 1.17], color=GREEN, alpha=0.08, label='±17% (base range)')
ax.scatter(scored['official_same_basis'], scored['estimate'], color=DARK, zorder=3)
for t in scored.itertuples():
    ax.annotate(t.iso3, (t.official_same_basis, t.estimate), fontsize=8, xytext=(4, 2), textcoords='offset points')
ax.set_xlabel('Government factor, same basis (kg/kWh)'); ax.set_ylabel('This dataset (kg/kWh)')
ax.set_title('Estimate vs government factors', loc='left'); ax.legend(frameon=False, loc='upper left')
ax.set_xlim(0, mx); ax.set_ylim(0, mx)
plt.tight_layout(); plt.show()
'''))

C.append(md(r'''
**European Environment Agency.** The EEA publishes an intensity for every EU country. It counts only the main power companies and splits heat-and-power plants its own way, so this is a different basis, shown rather than scored. The method was never tuned to it.
'''))

C.append(code(r'''
e = eea[(eea['year'] == eea['year'].max()) & eea['gap_pct'].notna()].copy()
e['country'] = e['iso3'].map(latest['country'])
e = e.sort_values('gap_pct')
print(f"EEA {int(e['year'].iloc[0])}: {len(e)} countries above 60 g/kWh, median gap {e['gap_pct'].abs().median():.1f}%, "
      f"typical lean {e['gap_pct'].median():+.1f}%, {(e['within_range'] == 'yes').sum()} of {len(e)} inside the row's range")
fig, ax = plt.subplots(figsize=(8, 6))
ax.barh(e['country'], e['gap_pct'], color=[GREEN if w == 'yes' else RED for w in e['within_range']])
ax.axvline(0, color=DARK, lw=1)
ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax.set_title('Gap to the EEA figure (green = inside our stated range)', loc='left')
plt.tight_layout(); plt.show()
'''))

C.append(md(r'''
Where a country's gap is outside its range (red), use the EEA or government figure for that country. Gas-heavy grids with small fossil shares can show large percentage gaps from a few grams per kWh.
'''))

C.append(md(r'''
## 7. Operational vs life-cycle: which belongs in Scope 2?

Life-cycle intensities (like Ember's, included for reference) add fuel supply and plant construction and use typical emissions per fuel. They are useful for comparing technologies, but adding them to Scope 2 double counts Scope 3 category 3. Here is how the two compare:
'''))

C.append(code(r'''
l = latest.dropna(subset=['lifecycle_ember_kg_co2e_per_kwh']).copy()
l['op_plus_upstream'] = l['operational_kg_co2e_per_kwh'] + l['upstream_kg_co2e_per_kwh']
fig, ax = plt.subplots(figsize=(6.2, 6))
mx = 1.4
ax.plot([0, mx], [0, mx], color=GREY, lw=1, ls='--')
ax.scatter(l['lifecycle_ember_kg_co2e_per_kwh'], l['operational_kg_co2e_per_kwh'], s=14, color=DARK, alpha=0.7, label='operational (Scope 2)')
ax.scatter(l['lifecycle_ember_kg_co2e_per_kwh'], l['op_plus_upstream'], s=14, color=GREEN, alpha=0.6, label='operational + upstream')
ax.set_xlim(0, mx); ax.set_ylim(0, mx)
ax.set_xlabel("Ember life-cycle (kg CO2e/kWh)"); ax.set_ylabel('This dataset (kg CO2e/kWh)')
ax.legend(frameon=False, loc='upper left'); ax.set_title('Operational and life-cycle, latest year', loc='left')
plt.tight_layout(); plt.show()
below = (l['operational_kg_co2e_per_kwh'] > l['lifecycle_ember_kg_co2e_per_kwh']).sum()
print(f"Operational above Ember's life-cycle figure in {below} of {len(l)} countries: usually less efficient plants "
      f"than the typical values a life-cycle figure assumes, or geothermal and oil shale counted at measured rates.")
'''))

C.append(md(r'''
## 8. Use it in your own pipeline

* **CSV:** the files in this dataset keep the same names across releases, so this notebook keeps working when a new version lands.
* **API, no key needed to read:** `https://api.greencalculus.com/v1/factors?section=grid_operational` (keys `grid.<iso3>.electricity.operational_estimate` and `grid.<iso3>.electricity.upstream_estimate`). [Get started in one minute](https://greencalculus.com/developers/?ref=kaggle-nb).
* **Reproduce it:** the [GitHub repository](https://github.com/greencalculus/operational-grid-emission-factors) rebuilds every file byte for byte from the original public downloads.

### Cite

> GreenCalculus (2026). *Operational Grid Emission Factors by Country, 2000–2025* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25444050

Licence: CC BY 4.0. Data from Ember, Eurostat, US EPA eGRID, Global Energy Monitor, UK DESNZ, the World Bank, New Zealand's Ministry for the Environment and ESMAP, each under its own open licence (listed in the dataset description).

If this notebook helped, an upvote helps others find it.
'''))

nb = nbf.v4.new_notebook(); nb.cells = C
nb.metadata = {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
               'language_info': {'name': 'python'}}
nbf.write(nb, sys.argv[1])
print('wrote', sys.argv[1], len(C), 'cells')
