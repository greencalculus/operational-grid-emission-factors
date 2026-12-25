"""Does release_check.py catch the mistakes it exists for?

    python3 scripts/test_release_check.py

Copies the repository to a temporary folder, plants one mistake at a time and requires release_check.py to fail on the
check named. The first five reproduce corrections made in releases 1.3.0 to 1.4.1. Runs on every push."""
import csv, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VER = re.search(r"^VER = '([\d.]+)'", open(os.path.join(ROOT, 'scripts', 'build_dataset.py')).read(), re.M).group(1)
MAIN = f'data/grid-operational-estimates-{VER}.csv'

def rows_edit(fn):
    def apply(d):
        p = os.path.join(d, MAIN)
        with open(p, newline='', encoding='utf-8') as f: rows = list(csv.DictReader(f))
        n = sum(1 for r in rows if fn(r))
        assert n, 'the planted mistake changed no row'
        with open(p, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return apply

def text_edit(path, old, new):
    def apply(d):
        p = os.path.join(d, path); s = open(p, encoding='utf-8').read()
        assert old in s, f'{old!r} not in {path}'
        open(p, 'w', encoding='utf-8').write(s.replace(old, new, 1))
    return apply

def set_(r, col, val):
    r[col] = val; return True

f5 = lambda x: f'{x:.5f}'
MISTAKES = [
    # (what was wrong, the check that must fail, how to plant it)
    ('1.4.1: losses valued at the operational factor only, upstream left out of the total',
     'losses, total = generation part + upstream part',
     rows_edit(lambda r: r['td_loss_total_kg_co2e_per_kwh_consumed'] != '' and set_(r, 'td_loss_total_kg_co2e_per_kwh_consumed', r['td_loss_kg_co2e_per_kwh_consumed']))),
    ('1.4.0: loss rate applied as L, not L / (1 - L), per kWh consumed',
     'losses, generation part = operational factor x S / (100 - S)',
     rows_edit(lambda r: r['td_loss_pct_of_supply'] != '' and set_(r, 'td_loss_kg_co2e_per_kwh_consumed', f5(float(r['operational_kg_co2e_per_kwh']) * float(r['td_loss_pct_of_supply']) / 100)))),
    ("1.4.0: a net importer's loss rate left as a share of its own generation",
     'losses: share of supply',
     rows_edit(lambda r: r['iso3'] == 'BEN' and r['td_loss_pct_of_supply'] != '' and set_(r, 'td_loss_pct_of_supply', r['td_loss_rate_pct_wb']))),
    ('1.4.0: a five-year average labelled as the latest year',
     "losses: each rate is the World Bank's figure for the year named",
     rows_edit(lambda r: r['iso3'] == 'USA' and r['td_loss_rate_pct_latest_wb'] != '' and set_(r, 'td_loss_rate_pct_latest_wb', '4.87'))),
    ('1.3.0: a government figure without an open licence labelled CC BY',
     'government figures',
     rows_edit(lambda r: r['official_reuse'] == 'cite_only' and set_(r, 'licence', 'CC BY 4.0'))),
    ('a loss rate taken from a later year than the row',
     "losses: each rate is the World Bank's figure for the year named",
     rows_edit(lambda r: r['iso3'] == 'ESP' and r['year'] == '2020' and set_(r, 'td_loss_rate_year_wb', '2021'))),
    ('a missing loss figure written as zero',
     'losses: the six loss columns are filled together or blank together',
     rows_edit(lambda r: r['iso3'] == 'TWN' and set_(r, 'td_loss_kg_co2e_per_kwh_consumed', '0.0'))),
    ('the upstream loss part computed from the wrong factor',
     'losses, upstream part = upstream factor x S / (100 - S)',
     rows_edit(lambda r: r['td_loss_upstream_kg_co2e_per_kwh_consumed'] != '' and set_(r, 'td_loss_upstream_kg_co2e_per_kwh_consumed', r['td_loss_kg_co2e_per_kwh_consumed']))),
    ('CO2e that is not the sum of its gases',
     'gases: AR5 CO2e',
     rows_edit(lambda r: r['iso3'] == 'IND' and set_(r, 'operational_kg_co2e_per_kwh', f5(float(r['operational_kg_co2e_per_kwh']) * 1.01)))),
    ('a new column with no definition',
     'DEFINITIONS.md',
     text_edit('DEFINITIONS.md', '| `td_loss_total_kg_co2e_per_kwh_consumed` |', '| `some_other_column` |')),
    ('a README worked example that no longer matches the data',
     'README grid losses',
     text_edit('README.md', 'total 0.01084 kg CO2e per kWh consumed', 'total 0.00917 kg CO2e per kWh consumed')),
    ('a README table figure that no longer matches the data',
     'README table of 20 large economies',
     text_edit('README.md', '| India | 2025 | 0.681 |', '| India | 2025 | 0.675 |')),
    ('a README accuracy figure that no longer matches the data',
     'README accuracy figures',
     text_edit('README.md', '| 3.1% | 4.4% |', '| 2.9% | 4.4% |')),
    ('1.4.2: a zero factor in a country that imports most of its electricity, with nothing to warn the reader',
     'warnings:',
     rows_edit(lambda r: r['iso3'] == 'LSO' and r['year'] == '2024' and set_(r, 'warnings', ''))),
    ('a near-zero warning on a row whose factor is not near zero',
     'warnings:',
     rows_edit(lambda r: r['iso3'] == 'LUX' and r['year'] == '2025' and set_(r, 'warnings', 'near_zero_factor_net_importer;high_net_imports'))),
    ('1.4.3 first build: a factor of 0.00001 in a net importer left unmarked because it is not exactly 0',
     'warnings:',
     rows_edit(lambda r: r['iso3'] == 'COD' and r['year'] == '2024' and set_(r, 'warnings', ''))),
    ('1.4.3 first build: a country importing most of its electricity left unmarked because its factor is not zero',
     'warnings:',
     rows_edit(lambda r: r['iso3'] == 'LUX' and r['year'] == '2025' and set_(r, 'warnings', ''))),
    ('a row that should carry both warnings carrying only one',
     'warnings:',
     rows_edit(lambda r: r['iso3'] == 'LSO' and r['year'] == '2024' and set_(r, 'warnings', 'high_net_imports'))),
    ('1.4.3 second build: a row with no net import figure left blank, as if both tests had been made',
     'warnings:',
     rows_edit(lambda r: r['iso3'] == 'QAT' and r['year'] == '2023' and set_(r, 'warnings', ''))),
    ('a missing-data warning on a row that has a net import figure',
     'warnings:',
     rows_edit(lambda r: r['iso3'] == 'QAT' and r['year'] == '2024' and set_(r, 'warnings', 'net_import_data_missing'))),
    ('a later-year rate missing from the list in DEFINITIONS.md',
     'README warnings and measured rate years',
     text_edit('DEFINITIONS.md', 'gas 2005 from 2007, ', '')),
    ('a later-year rate listed under the wrong country in DEFINITIONS.md',
     'README warnings and measured rate years',
     text_edit('DEFINITIONS.md', 'Czechia (oil 2016 from 2017)', 'Slovenia (oil 2016 from 2017)')),
    ('the acknowledgement reworded so that it implies certification',
     'acknowledgement:',
     text_edit('README.md', 'It does not constitute certification', 'It constitutes certification')),
    ('a README count of high-import rows that no longer matches the data',
     'README warnings and measured rate years',
     text_edit('README.md', 'It marks 467 country-years', 'It marks 466 country-years')),
    ('a measured rate labelled with the row year although it came from the year before',
     'measured rate years',
     rows_edit(lambda r: r['iso3'] == 'ESP' and r['year'] == '2025' and set_(r, 'measured_rate_years', 'coal:2025 gas:2025 oil:2025'))),
    ('a measured rate with no year given',
     'measured rate years',
     rows_edit(lambda r: r['iso3'] == 'DEU' and r['year'] == '2020' and set_(r, 'measured_rate_years', ''))),
    ('a README count of warned rows that no longer matches the data',
     'README warnings and measured rate years',
     text_edit('README.md', 'It marks 106 country-years', 'It marks 105 country-years')),
    ('the citation file left on the previous version',
     'version:',
     text_edit('CITATION.cff', f'version: "{VER}"', 'version: "1.0.0"')),
]

def run(d):
    p = subprocess.run([sys.executable, os.path.join(d, 'scripts', 'release_check.py')], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr

failed = []
with tempfile.TemporaryDirectory() as tmp:
    def fresh(i):
        d = os.path.join(tmp, f'c{i}')
        shutil.copytree(ROOT, d, ignore=shutil.ignore_patterns('.git', 'raw', '__pycache__', '*.ipynb')); return d
    code, out = run(fresh('clean'))
    if code != 0: sys.exit('release_check.py fails on the untouched repository:\n' + out)
    for i, (what, must_fail, plant) in enumerate(MISTAKES):
        d = fresh(i); plant(d); code, out = run(d)
        fails = [l.strip() for l in out.split('FAILED:')[-1].splitlines() if l.startswith('  ') and not l.startswith('    ')] if code else []
        ok = code == 1 and any(l.startswith(must_fail) for l in fails)
        print(('caught  ' if ok else 'MISSED  ') + what)
        if not ok: failed.append((what, fails or out[-400:]))
if failed:
    for what, got in failed: print(f'\nNOT CAUGHT: {what}\n  release_check said: {got}')
    sys.exit(1)
print(f'\nall {len(MISTAKES)} planted mistakes were caught')
