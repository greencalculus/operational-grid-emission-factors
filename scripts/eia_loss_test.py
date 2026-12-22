"""Test, not part of the build: could the US EIA's international statistics fill the loss rates the World Bank lacks?

    python3 scripts/eia_loss_test.py path/to/INTL.zip      # https://api.eia.gov/bulk/INTL.zip (US public domain)

Puts EIA's distribution losses on the same footing as td_loss_pct_of_supply (losses / (net generation + net imports,
if positive)) and compares them with this dataset's figure wherever the World Bank rate is for the row's own year.
Result with the file of 22 December 2026 (README, Grid losses): close agreement overall, weaker for small grids,
which are the ones missing. EIA figures are therefore not used. Rerun before reconsidering."""
import csv, glob, json, os, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WANT = {'INTL.2-9': 'loss', 'INTL.2-12': 'gen', 'INTL.2-23': 'ni'}   # distribution losses, net generation, net imports
D = {v: {} for v in WANT.values()}
z = zipfile.ZipFile(sys.argv[1])
for line in z.open(z.namelist()[0]):
    if b'INTL.2-' not in line: continue
    x = json.loads(line); sid = x.get('series_id', '')
    m = sid.split('-')
    if len(m) == 4 and '-'.join(m[:2]) in WANT and m[3] == 'BKWH.A' and len(m[2]) == 3:
        D[WANT['-'.join(m[:2])]][m[2]] = {int(y): v for y, v in x['data'] if isinstance(v, (int, float))}

def eia_share(iso, y):
    try: g, l = D['gen'][iso][y], D['loss'][iso][y]
    except KeyError: return None
    sup = g + max(D['ni'].get(iso, {}).get(y, 0), 0)
    return 100 * l / sup if sup > 0 else None

rows = list(csv.DictReader(open(glob.glob(os.path.join(ROOT, 'data', 'grid-operational-estimates-*.csv'))[0], newline='', encoding='utf-8')))
def stats(label, pairs):
    a = sorted(abs(e - w) for w, e in pairs); rel = sorted(abs(e - w) / w * 100 for w, e in pairs if w > 0)
    print(f'{label}: n={len(a):,}; difference in percentage points: median {a[len(a) // 2]:.2f}, 80% within {a[int(len(a) * .8)]:.2f}; '
          f'within a quarter of the World Bank-based figure: {100 * sum(x <= 25 for x in rel) / len(rel):.0f}%')
allp, recent, small, small_recent = [], [], [], []
for r in rows:
    if r['td_loss_pct_of_supply'] == '' or r['td_loss_rate_year_wb'] != r['year']: continue
    y = int(r['year']); e = eia_share(r['iso3'], y)
    if e is None: continue
    p = (float(r['td_loss_pct_of_supply']), e); allp.append(p)
    if y >= 2020: recent.append(p)
    if D['gen'][r['iso3']][y] < 2:
        small.append(p)
        if y >= 2020: small_recent.append(p)
stats('all country-years both sources cover', allp); stats('2020 onwards', recent)
stats('grids under 2 TWh a year', small); stats('grids under 2 TWh a year, 2020 onwards', small_recent)
latest = {}
for r in rows: latest[r['iso3']] = r
miss = sorted(i for i, r in latest.items() if r['td_loss_pct_of_supply'] == '')
got = {i: eia_share(i, int(latest[i]['year'])) for i in miss}
print(f'{len(miss)} countries have no loss figure in their latest year; EIA has one for {sum(v is not None for v in got.values())}; '
      f'of those countries, {sum(D["gen"].get(i, {}).get(int(latest[i]["year"]), 9) < 2 for i in miss)} generate under 2 TWh a year')
print('EIA shares under 2%:', {i: round(v, 1) for i, v in got.items() if v is not None and v < 2})
flat = [i for i in miss if all(eia_share(i, y) is not None for y in (2022, 2023, 2024)) and abs(eia_share(i, 2022) - eia_share(i, 2023)) < 0.05 and abs(eia_share(i, 2023) - eia_share(i, 2024)) < 0.05]
print(f'same rate to 0.05 points in 2022, 2023 and 2024: {len(flat)} of the {len(miss)}')
