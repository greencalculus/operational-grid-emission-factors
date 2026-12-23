"""Validation table: dataset estimate vs every official national factor, put on the same basis."""
import csv, json, os, statistics as st
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = os.path.join(ROOT, 'inputs'); VER = '1.4.3'
OL = json.load(open(os.path.join(H, 'official_licences.json'), encoding='utf-8'))['sources']  # v1.4.0: publisher reuse terms
rows = {(r['iso3'], int(r['year'])): r for r in csv.DictReader(open(os.path.join(ROOT, 'data', f'grid-operational-estimates-{VER}.csv')))}
EMBER = os.path.join(os.environ.get('GRIDOP_RAW', os.path.join(ROOT, 'raw')), 'ember_release_generation_yearly_global_2026-12-01.csv')
gen = {}
for x in csv.DictReader(open(EMBER)):
    if x['Area type'] == 'Country or economy' and x['ISO 3 code'] and x['Generation (TWh)'] and x['Electricity source'] in ('Total generation', 'Net imports'):
        gen.setdefault((x['ISO 3 code'], int(x['Year'])), {})[x['Electricity source']] = float(x['Generation (TWh)'])
# v1.4.1: World Bank loss rate for the government factor's own year (latest earlier year, at most 3 back), not a 5-year average
WB_LOSS = {iso: {int(y): v for y, v in s.items()} for iso, s in json.load(open(os.path.join(H, 'wb_td_losses.json')))['series'].items()}
def loss_at(iso, y):
    s = WB_LOSS.get(iso, {})
    for yy in range(y, y - 4, -1):
        if yy in s: return s[yy] / 100
    raise SystemExit(f'no World Bank loss rate for {iso} {y} or the 3 years before')
CLASS = {  # read from each official row's boundary text, 20 Dec 2026
    'AUT': ('flag', 'imports counted at exporters\' factors; 6% losses in'), 'NOR': ('flag', 'imports counted'),
    'ZAF': ('flag', 'imports counted; per kWh consumed'), 'DEU': ('flag', 'per kWh consumed'), 'FRA': ('flag', 'per kWh delivered'),
    'JPN': ('flag', 'per kWh supplied, fiscal year'), 'TWN': ('flag', 'per kWh sold by the public utility'),
    'POL': ('flag', 'CHP fuel split to heat (equivalent production)'), 'MEX': ('flag', 'losses in or out not stated'),
    'CAN': ('losses', 'consumption basis, losses in'), 'KOR': ('losses', 'consumption end, losses in'),
    'IRL': ('imports_denominator', 'divided by electricity available for final consumption'),
    'GBR': ('publisher_same_basis', 'the headline figure includes imports; this is DESNZ’s UK-only figure, 0.156'),
}
# The publisher's own figure on our basis, where it publishes one (read 20 Dec 2026).
PUBLISHED_SAME_BASIS = {'GBR': 0.15564}  # DESNZ 2026 methodology paper, Table 8: UK generation, imports excluded, data year 2025
out = []
for fn in ('official_factors.json',):
    for F in json.load(open(os.path.join(H, fn)))['factors']:
        k = F.get('key') or F['factor']['key']; G = F['factor']
        if not (k.endswith('.electricity.location_based') and k.count('.') == 3): continue
        iso = k.split('.')[1].upper()
        if any(o['iso3'] == iso for o in out): continue
        ry = str(G.get('reference_year') or '2024'); y = min(int(''.join(c for c in ry if c.isdigit())[:4] or 2024), 2025)
        r = rows.get((iso, y)) or rows.get((iso, y - 1))
        if not r: continue
        est = float(r['operational_kg_co2_per_kwh'] if G.get('gas') == 'CO2' else r['operational_kg_co2e_per_kwh'])
        cls, why = CLASS.get(iso, ('clean', 'generation basis'))
        v = G['value']; adj = v
        if cls == 'losses': adj = v * (1 - loss_at(iso, y))
        if cls == 'publisher_same_basis': adj = PUBLISHED_SAME_BASIS[iso]
        if cls == 'imports_denominator':
            # losses are a share of the country's own generation (World Bank), so they come off as loss x generation (v1.4.1)
            g = gen[(iso, y)]; adj = v * (g['Total generation'] + g.get('Net imports', 0) - loss_at(iso, y) * g['Total generation']) / g['Total generation']
        gap = (est - adj) / adj * 100 if adj > 0.05 else None
        out.append(dict(iso3=iso, year=y, official=v, gas=G.get('gas'), official_source=F['source']['id'], comparison=cls, note=why,
                        official_same_basis=round(adj, 4), estimate=round(est, 4), gap_pct='' if gap is None else round(gap, 1),
                        official_reuse=OL[F['source']['id']]['reuse']))
out.sort(key=lambda o: o['iso3'])
with open(os.path.join(ROOT, 'data', f'validation-{VER}.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for o in out: print(o['iso3'], o['year'], o['comparison'], o['official_same_basis'], o['estimate'], o['gap_pct'])
for lab, sel in (('comparable (clean + adjusted)', lambda o: o['comparison'] != 'flag'), ('all', lambda o: True)):
    gaps = sorted(abs(o['gap_pct']) for o in out if o['gap_pct'] != '' and sel(o))
    print(f"{lab}: n={len(gaps)} median {st.median(gaps):.1f}%  p80 {gaps[int(len(gaps)*.8)]:.1f}%  max {gaps[-1]:.1f}%  bias {st.median([o['gap_pct'] for o in out if o['gap_pct'] != '' and sel(o)]):+.1f}%")

# ---------- second check (v1.2.0): EEA country intensities, a different boundary, reported not scored
EEA = json.load(open(os.path.join(H, 'eea_intensity.json'), encoding='utf-8'))
eea_out = []
for yr in ('2023', '2010'):
    for iso, v in sorted(EEA[yr].items()):
        r = rows.get((iso, int(yr)))
        if not r: continue
        est = float(r['operational_kg_co2e_per_kwh'])
        gap = (est * 1000 - v) / v * 100 if v >= 60 else None
        eea_out.append(dict(iso3=iso, year=int(yr), eea_g_co2e_per_kwh=v, estimate_g=round(est * 1000), gap_pct='' if gap is None else round(gap, 1),
                            flags=r['flags'], uncertainty_pct=r['uncertainty_pct'],
                            within_range='' if gap is None else ('yes' if abs(gap) <= float(r['uncertainty_pct']) else 'no')))
with open(os.path.join(ROOT, 'data', f'validation-eea-{VER}.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(eea_out[0])); w.writeheader(); w.writerows(eea_out)
for yr in (2023, 2010):
    sel = [o for o in eea_out if o['year'] == yr and o['gap_pct'] != '']
    a = sorted(abs(o['gap_pct']) for o in sel)
    print(f"EEA {yr}: n={len(a)} median {st.median(a):.1f}%  p80 {a[int(len(a)*.8)]:.1f}%  bias {st.median([o['gap_pct'] for o in sel]):+.1f}%  within own range {sum(o['within_range']=='yes' for o in sel)}/{len(sel)}")
    for grp, fn in (('no flag', lambda o: not o['flags']), ('chp', lambda o: 'chp_not_allocated' in o['flags']), ('us default, no chp', lambda o: 'us_fleet_default_used' in o['flags'] and 'chp' not in o['flags'])):
        g = sorted(abs(o['gap_pct']) for o in sel if fn(o))
        if g: print(f"   {grp:20} n={len(g)} median {st.median(g):.1f}% max {g[-1]:.1f}%  signed median {st.median([o['gap_pct'] for o in sel if fn(o)]):+.1f}%")
