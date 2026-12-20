"""Release 1.3.0: measured fossil fleet emission rates from Eurostat energy balances.

For each country, year and fuel group: CO2 of the fuel burnt (transformation input, TJ net calorific value,
times the fuel emission factors printed in Commission Implementing Regulation (EU) 2018/2066, Annex VI, Table 1,
which reprints IPCC 2006 defaults; the EU text is free to reuse, the IPCC tables are not) divided by the
electricity produced (GWh gross). CO2 only here: build_dataset.py adds CH4 and N2O with eGRID's measured
CO2e/CO2 ratio for the same fuel. Electricity-only
plants count in full; heat-and-power plants are split by the efficiency method of the GHG Protocol's CHP
allocation guidance, with its default reference efficiencies (electricity 35%, heat 80%):
electricity share = (E/0.35) / (E/0.35 + H/0.80). Main-activity and autoproducer plants.

Inputs: inputs/eurostat/nrg_bal_c-TI_EHG_*.json, inputs/eurostat/nrg_bal_peh-G?P_*.json (Eurostat, CC BY 4.0, release of
2026-12-17; URLs in inputs/eurostat/RETRIEVED). Output: inputs/eurostat_rates.json  {iso3: {year: {fuel: {g, twh, eff_eo}}}}
"""
import json, os, glob
H = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'inputs'); RAW = H
# t CO2/TJ NCV from (EU) 2018/2066 Annex VI Table 1 (inputs/eu-mrr-2018-2066-annex-vi-table1.txt). Not printed there:
# kerosene-type jet fuel takes 'Kerosene (other than jet kerosene)' 71.9; brown coal briquettes take 'Patent fuel' 97.5;
# peat products take 'Peat' 106.0; motor gasoline, crude oil, NGL and the rest are printed.
CO2 = {'C0110': 98.3, 'C0121': 94.6, 'C0129': 94.6, 'C0210': 96.1, 'C0220': 101.0, 'C0311': 107.0, 'C0312': 107.0,
       'C0320': 97.5, 'C0330': 97.5, 'C0340': 80.7, 'P1100': 106.0, 'P1200': 106.0, 'S2000': 107.0, 'G3000': 56.1,
       'O4100_TOT': 73.3, 'O4200': 64.2, 'O4300': 73.3, 'O4610': 57.6, 'O4620': 61.6, 'O4630': 63.1, 'O4640': 73.3,
       'O4652XR5210B': 69.3, 'O4661XR5230B': 71.9, 'O4669': 71.9, 'O4671XR5220B': 74.1, 'O4680': 77.4, 'O4691': 73.3,
       'O4692': 73.3, 'O4693': 73.3, 'O4694': 97.5, 'O4695': 80.7, 'O4699': 73.3}
GROUP = {}
for s in CO2:
    GROUP[s] = 'coal' if s[0] in 'CP' else 'oil_shale' if s == 'S2000' else 'gas' if s == 'G3000' else 'oil'
def ef(s):  # t CO2 per TJ
    return CO2[s]
GEO = {'EL': 'GRC', 'UK': 'GBR', 'XK': 'XKX'}
def iso3(g):
    import csv
    return GEO.get(g) or ISO2.get(g)
# ISO2->ISO3 from the Ember file's own country list via pycountry-free table built from GEM/Ember names is
# overkill; the 41 Eurostat geos are fixed, so list them.
ISO2 = dict(AL='ALB', AT='AUT', BA='BIH', BE='BEL', BG='BGR', CY='CYP', CZ='CZE', DE='DEU', DK='DNK', EE='EST', ES='ESP',
            FI='FIN', FR='FRA', GE='GEO', HR='HRV', HU='HUN', IE='IRL', IS='ISL', IT='ITA', LT='LTU', LU='LUX', LV='LVA',
            MD='MDA', ME='MNE', MK='MKD', MT='MLT', NL='NLD', NO='NOR', PL='POL', PT='PRT', RO='ROU', RS='SRB', SE='SWE',
            SI='SVN', SK='SVK', TR='TUR', UA='UKR')
def load(path):
    d = json.load(open(path)); dims = d['id']; size = d['size']; cat = {k: d['dimension'][k]['category']['index'] for k in dims}
    inv = {k: {v: c for c, v in cat[k].items()} for k in dims}
    out = {}
    for flat, val in d['value'].items():
        i = int(flat); co = {}
        for k, n in zip(reversed(dims), reversed(size)):
            co[k] = inv[k][i % n]; i //= n
        out[(co['siec'], co['geo'], int(co['time']))] = float(val)
    return out
E = os.path.join(RAW, 'eurostat')
TI = {k: load(f'{E}/nrg_bal_c-TI_EHG_{k}_E.json') for k in ('MAPE', 'APE', 'MAPCHP', 'APCHP')}
GE = {k: load(f'{E}/nrg_bal_peh-GEP_{k}.json') for k in ('MAPE', 'APE', 'MAPCHP', 'APCHP')}
GH = {k: load(f'{E}/nrg_bal_peh-GHP_{k}.json') for k in ('MAPCHP', 'APCHP')}
g0 = lambda t, s, geo, y: t.get((s, geo, y), 0.0)
res = {}
for geo, i3 in ISO2.items() | GEO.items():
    for y in range(2000, 2025):
        for fu in ('coal', 'gas', 'oil', 'oil_shale'):
            S = [s for s in CO2 if GROUP[s] == fu]
            co2_eo = sum((g0(TI['MAPE'], s, geo, y) + g0(TI['APE'], s, geo, y)) * ef(s) for s in S)
            co2_chp = sum((g0(TI['MAPCHP'], s, geo, y) + g0(TI['APCHP'], s, geo, y)) * ef(s) for s in S)
            tj_eo = sum(g0(TI['MAPE'], s, geo, y) + g0(TI['APE'], s, geo, y) for s in S)
            e_eo = sum(g0(GE['MAPE'], s, geo, y) + g0(GE['APE'], s, geo, y) for s in S)
            e_chp = sum(g0(GE['MAPCHP'], s, geo, y) + g0(GE['APCHP'], s, geo, y) for s in S)
            h_chp = sum(g0(GH['MAPCHP'], s, geo, y) + g0(GH['APCHP'], s, geo, y) for s in S)
            e = e_eo + e_chp
            if e < 100: continue  # under 0.1 TWh: too small to measure a fleet rate
            alloc = (e_chp / 0.35) / (e_chp / 0.35 + h_chp / 0.80) if e_chp + h_chp else 0
            g = (co2_eo + co2_chp * alloc) / e  # t/GWh = g/kWh
            eff = e_eo * 3.6 / tj_eo if tj_eo and e_eo >= 100 else None
            if eff is not None and not (0.2 <= eff <= 0.65): continue  # implausible: reporting gap
            if not (200 <= g <= 1600): continue
            res.setdefault(i3, {}).setdefault(str(y), {})[fu] = dict(g=round(g), twh=round(e / 1000, 2),
                eff_eo=round(eff, 3) if eff else None, chp_share=round(e_chp / e, 2))
json.dump({'_about': 'Measured fleet emission rates, g CO2/kWh gross (CO2 only), from Eurostat nrg_bal_c + nrg_bal_peh (CC BY 4.0) and the fuel factors of (EU) 2018/2066 Annex VI Table 1; CHP split by the GHG Protocol efficiency method (35% electricity, 80% heat). Built by step2c_eurostat.py.', 'rates': res},
          open(os.path.join(H, 'eurostat_rates.json'), 'w'), indent=0, sort_keys=True)
for i3 in ('BGR', 'POL', 'DEU', 'CZE', 'HRV', 'LVA', 'SVN', 'EST', 'ESP', 'BEL', 'ITA', 'GBR', 'TUR', 'SRB', 'BIH', 'NLD', 'GRC'):
    r = res.get(i3, {}).get('2023', {})
    print(i3, {f: (v['g'], v['eff_eo'], v['chp_share']) for f, v in r.items()})
