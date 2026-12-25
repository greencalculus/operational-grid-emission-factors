"""Release check: is every published figure what its description says it is?

    python3 scripts/release_check.py                 # the files in data/ and the documents in this repository
    python3 scripts/release_check.py --package DIR   # a fresh download (Zenodo or Kaggle files in one folder): checksums, formulas, worked cases
    python3 scripts/release_check.py --publish       # also requires the version DOI and release date to be filled in

It reads only published files, never the build script's variables, so it tests what a user receives:
  1. Formulas. The operational factor, the gas, upstream, range and loss columns are recomputed from the other
     published columns (loss rates also from the World Bank input) and must agree within the rounding of the
     published digits. Columns copied from inputs (plant rates, CHP share, net imports, Ember's life-cycle figure)
     are not recomputed here; the build reproduces them from the raw downloads.
  2. Definitions. Every column must have an entry in DEFINITIONS.md, which names the source or standard it follows.
  3. Documents. The figures README.md takes from the data files (tables, worked examples, counts, accuracy) are
     recomputed. Figures it quotes from inputs, such as eGRID plant rates, are not.
Exit code 1 if anything disagrees. Runs on every push (.github/workflows/check.yml). See RELEASE-CHECKLIST.md."""
import csv, glob, hashlib, json, os, re, statistics as st, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = sys.argv[sys.argv.index('--package') + 1] if '--package' in sys.argv else None
PUBLISH = '--publish' in sys.argv
T5 = 0.5e-5      # a figure published to 5 decimals is within this of the unrounded one
EPS = 1e-9
problems, passed, CASES = [], [], []


def check(name):
    def wrap(fn):
        try:
            out = [str(x) for x in (fn() or [])]
        except Exception as e:          # data too broken for the check to finish is a failure of that check, not a crash
            out = [f'could not finish: {type(e).__name__}: {e}']
        if out:
            problems.append(f'{name}: {len(out)} problem(s)')
            problems.extend('    ' + o for o in out[:8])
            if len(out) > 8: problems.append(f'    ... and {len(out) - 8} more')
        else:
            passed.append(name)
        return fn
    return wrap


def num(v): return None if v == '' else float(v)
def rd(x, n): return f'{x:.{n}f}'


# ---------------------------------------------------------------- load
if PKG:
    DP = json.load(open(os.path.join(PKG, 'datapackage.json'), encoding='utf-8'))
    VER = DP['version']
    def path(stem):
        hits = [p for p in glob.glob(os.path.join(PKG, '**', '*.csv'), recursive=True)
                if re.fullmatch(re.escape(stem) + r'(-government-factors)?(-[\d.]+)?\.csv', os.path.basename(p))]
        if len(hits) != 1: sys.exit(f'{stem}: expected one file in {PKG}, found {hits}')
        return hits[0]
else:
    DP = json.load(open(os.path.join(ROOT, 'datapackage.json'), encoding='utf-8'))
    VER = re.search(r"^VER = '([\d.]+)'", open(os.path.join(ROOT, 'scripts', 'build_dataset.py')).read(), re.M).group(1)
    def path(stem): return os.path.join(ROOT, 'data', f'{stem}-{VER}.csv')

def load(stem):
    with open(path(stem), newline='', encoding='utf-8') as f: return list(csv.DictReader(f))
ROWS, VAL, EEA = load('grid-operational-estimates'), load('validation'), load('validation-eea')
COLS = list(ROWS[0])
LATEST = {}
for r in ROWS:
    if r['iso3'] not in LATEST or int(r['year']) > int(LATEST[r['iso3']]['year']): LATEST[r['iso3']] = r
BY = {(r['iso3'], int(r['year'])): r for r in ROWS}
LOSS_COLS = ['td_loss_rate_pct_wb', 'td_loss_rate_year_wb', 'td_loss_pct_of_supply', 'td_loss_kg_co2e_per_kwh_consumed',
             'td_loss_upstream_kg_co2e_per_kwh_consumed', 'td_loss_total_kg_co2e_per_kwh_consumed']
def k(S): return S / (100 - S)            # kWh lost per kWh consumed, S in percent of what the grid carries
def tag(r): return f"{r['iso3']} {r['year']}"


# ---------------------------------------------------------------- 0. a fresh download is the file the descriptor declares
if PKG:
    @check('package: sizes and SHA-256 match datapackage.json')
    def _():
        out = []
        for res in DP['resources']:
            stem = re.sub(r'-[\d.]+$', '', res['name']); p = path(stem)
            h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
            if os.path.getsize(p) != res['bytes']: out.append(f'{os.path.basename(p)}: {os.path.getsize(p)} bytes, declared {res["bytes"]}')
            if 'sha256:' + h != res['hash']: out.append(f'{os.path.basename(p)}: sha256 {h}, declared {res["hash"]}')
        return out

    @check('package: columns are the ones datapackage.json describes')
    def _():
        want = [f['name'] for f in DP['resources'][0]['schema']['fields']]
        return [] if want == COLS else [f'file has {[c for c in COLS if c not in want]} extra, lacks {[c for c in want if c not in COLS]}']


# ---------------------------------------------------------------- 1. structure
@check('rows: one per country and year, 2000-2025, key figures present')
def _():
    out, seen = [], set()
    for r in ROWS:
        key = (r['iso3'], r['year'])
        if key in seen: out.append(f'duplicate {key}')
        seen.add(key)
        if not re.fullmatch(r'[A-Z]{3}', r['iso3']) or not 2000 <= int(r['year']) <= 2025: out.append(f'bad key {key}')
        for c in ('operational_kg_co2e_per_kwh', 'operational_kg_co2_per_kwh', 'operational_kg_co2e_ar6_per_kwh', 'upstream_kg_co2e_per_kwh',
                  'uncertainty_pct', 'operational_g_ch4_per_kwh', 'operational_g_n2o_per_kwh', 'boundary', 'method', 'licence', 'estimate_sources'):
            if r[c] == '': out.append(f'{tag(r)}: {c} is blank')
        for c in COLS:
            if 'e-' in r[c].lower() and c not in ('estimate_sources', 'official_terms', 'boundary', 'method', 'licence', 'country'):
                out.append(f'{tag(r)}: {c} in exponent notation ({r[c]})')
    return out

@check('method: every row names this version')
def _():
    return sorted({f"method says {r['method']!r}" for r in ROWS if not r['method'].endswith(' v' + VER)})


# ---------------------------------------------------------------- 2. formulas, recomputed from published columns
@check('gases: AR5 CO2e = CO2 + 28 x CH4 + 265 x N2O')
def _():
    out = []
    for r in ROWS:
        want = num(r['operational_kg_co2_per_kwh']) + (28 * num(r['operational_g_ch4_per_kwh']) + 265 * num(r['operational_g_n2o_per_kwh'])) / 1000
        tol = 2 * T5 + (28 + 265) * T5 / 1000 + EPS
        if abs(num(r['operational_kg_co2e_per_kwh']) - want) > tol: out.append(f"{tag(r)}: CO2e {r['operational_kg_co2e_per_kwh']}, gases give {want:.5f}")
    return out

@check('gases: AR6 CO2e lies between CH4 at 27.0 (all biomass) and 29.8 (all fossil), N2O at 273')
def _():
    out = []
    for r in ROWS:
        co2, ch4, n2o = num(r['operational_kg_co2_per_kwh']), num(r['operational_g_ch4_per_kwh']), num(r['operational_g_n2o_per_kwh'])
        lo, hi = co2 + (27.0 * ch4 + 273 * n2o) / 1000, co2 + (29.8 * ch4 + 273 * n2o) / 1000
        tol = 2 * T5 + (29.8 + 273) * T5 / 1000 + EPS
        if not lo - tol <= num(r['operational_kg_co2e_ar6_per_kwh']) <= hi + tol: out.append(f"{tag(r)}: AR6 {r['operational_kg_co2e_ar6_per_kwh']} outside {lo:.5f}-{hi:.5f}")
    return out

@check('mix: fuel shares add up, and shares x plant rates give the operational factor')
def _():
    out = []
    for r in ROWS:
        c, g, o, f, b, geo = (num(r[x + '_share_pct']) for x in ('coal', 'gas', 'oil', 'fossil', 'bio', 'geothermal'))
        if abs(f - c - g - o) > 0.151: out.append(f'{tag(r)}: coal+gas+oil {c + g + o:.1f} vs fossil {f}')
        if f + b + geo > 100.16: out.append(f'{tag(r)}: fossil+bio+geothermal {f + b + geo:.1f} > 100')
        mix = (c * num(r['coal_rate_g']) + g * num(r['gas_rate_g']) + o * num(r['oil_rate_g']) + geo * (num(r['geothermal_rate_g']) or 0)) / 100
        resid = num(r['operational_kg_co2e_per_kwh']) * 1000 - mix      # what is left is biomass plants' CH4 and N2O, under 20 g CO2e/kWh of biomass power
        if not -2.5 <= resid <= b / 100 * 20 + 2.5: out.append(f'{tag(r)}: shares x rates give {mix:.1f} g, factor is {num(r["operational_kg_co2e_per_kwh"]) * 1000:.1f} g')
    return out

# UK Government GHG Conversion Factors 2026, well-to-tank per unit of combustion (the same cells build_dataset.py cites)
WTT = {'coal': 0.05629 / 0.32247, 'gas': 0.03021 / 0.18231, 'oil': 0.05913 / 0.26813}
@check('upstream: fossil shares x plant rates x UK well-to-tank ratios, plus a biomass term')
def _():
    out = []
    for r in ROWS:
        fos = sum(num(r[x + '_share_pct']) * num(r[x + '_rate_g']) * WTT[x] for x in WTT) / 100
        resid = num(r['upstream_kg_co2e_per_kwh']) * 1000 - fos         # biomass supply chain, under 30 g CO2e/kWh of biomass power
        if not -0.6 <= resid <= num(r['bio_share_pct']) / 100 * 30 + 0.6: out.append(f'{tag(r)}: upstream {num(r["upstream_kg_co2e_per_kwh"]) * 1000:.2f} g, fossil part alone {fos:.2f} g')
    return out

@check('range: 17 with no flag, 30 for unallocated CHP or default geothermal, 20 for any other flag')
def _():
    out = []
    for r in ROWS:
        fl = [x for x in r['flags'].split(';') if x]
        want = 30 if ('chp_not_allocated' in fl or 'geothermal_default_rate' in fl) else 20 if fl else 17
        if int(r['uncertainty_pct']) != want: out.append(f"{tag(r)}: range {r['uncertainty_pct']}, flags {fl} give {want}")
    return out

@check('losses: the six loss columns are filled together or blank together, never zero for missing')
def _():
    out = []
    for r in ROWS:
        filled = [c for c in LOSS_COLS if r[c] != '']
        if 0 < len(filled) < len(LOSS_COLS): out.append(f'{tag(r)}: only {filled} filled')
        if (r['td_loss_rate_pct_latest_wb'] == '') != (r['td_loss_rate_latest_year_wb'] == ''): out.append(f'{tag(r)}: latest rate and its year disagree')
        if filled and r['td_loss_rate_pct_latest_wb'] == '': out.append(f'{tag(r)}: yearly rate without a latest rate')
    return out

WB = None
_wb = os.path.join(ROOT, 'inputs', 'wb_td_losses.json')
if os.path.exists(_wb): WB = {i: {int(y): v for y, v in s.items()} for i, s in json.load(open(_wb, encoding='utf-8'))['series'].items()}
@check("losses: each rate is the World Bank's figure for the year named, never a later year, at most 3 years back")
def _():
    out = []
    for r in ROWS:
        if r['td_loss_rate_pct_wb'] == '':
            if WB and any(y in WB.get(r['iso3'], {}) for y in range(int(r['year']) - 3, int(r['year']) + 1)): out.append(f'{tag(r)}: blank, but the World Bank has a figure within 3 years')
            continue
        y, ly, lat = int(r['year']), int(r['td_loss_rate_year_wb']), int(r['td_loss_rate_latest_year_wb'])
        if not y - 3 <= ly <= y: out.append(f'{tag(r)}: loss year {ly}')
        if ly > lat: out.append(f'{tag(r)}: loss year {ly} after the latest year {lat}')
        if ly == lat and r['td_loss_rate_pct_wb'] != r['td_loss_rate_pct_latest_wb']: out.append(f'{tag(r)}: rate for the latest year differs from the latest rate')
        if WB:
            s = WB.get(r['iso3'], {})
            if ly not in s or rd(round(s[ly], 2), 2) != rd(num(r['td_loss_rate_pct_wb']), 2): out.append(f"{tag(r)}: {r['td_loss_rate_pct_wb']} for {ly}, World Bank has {s.get(ly)}")
            if any(yy in s for yy in range(ly + 1, y + 1)): out.append(f'{tag(r)}: a later World Bank year up to {y} exists than the {ly} used')
            if max(s) != lat or rd(round(s[lat], 2), 2) != rd(num(r['td_loss_rate_pct_latest_wb']), 2): out.append(f'{tag(r)}: latest {lat} {r["td_loss_rate_pct_latest_wb"]}, World Bank latest {max(s)} {s[max(s)]}')
    return out

ES = None
_es = os.path.join(ROOT, 'inputs', 'eurostat_rates.json')
if os.path.exists(_es): ES = json.load(open(_es, encoding='utf-8'))['rates']
NEAREST = (0, -1, 1, -2, 2)     # the order the build tries years in
def rate_years(r): return [(f, int(y)) for f, y in (x.split(':') for x in r['measured_rate_years'].split())]
@check('measured rate years: one year for each fuel with a Eurostat rate, within two years of the row, the nearest year Eurostat reports')
def _():
    out = []
    for r in ROWS:
        basis = dict(x.split(':', 1) for x in r['rate_basis'].split())
        want = [f for f in ('coal', 'gas', 'oil') if 'eurostat' in basis[f]]
        got = rate_years(r)
        if [f for f, _ in got] != want: out.append(f"{tag(r)}: years for {[f for f, _ in got]}, rate_basis has Eurostat rates for {want}"); continue
        y = int(r['year'])
        for f, my in got:
            if abs(my - y) > 2: out.append(f'{tag(r)}: {f} rate from {my}, more than two years from the row')
            if ES:
                key = 'oil_shale' if basis[f] == 'oil_shale_eurostat' else f
                s = ES.get(r['iso3'], {})
                first = next((y + d for d in NEAREST if s.get(str(y + d), {}).get(key)), None)
                if first != my: out.append(f'{tag(r)}: {f} rate said to be from {my}, the nearest Eurostat year is {first}')
    return out

NEAR_ZERO_KG = 0.01; IMPORT_WARN_PCT = 25
def warned(r):   # the warnings a row should carry, from its two published columns alone
    ni = num(r['net_imports_pct_of_demand'])
    if ni is None: return 'net_import_data_missing'
    return ';'.join(w for w, on in (('near_zero_factor_net_importer', num(r['operational_kg_co2e_per_kwh']) < NEAR_ZERO_KG and ni > 0),
                                    ('high_net_imports', ni >= IMPORT_WARN_PCT)) if on)
@check('warnings: near_zero_factor_net_importer exactly where the factor is under 0.01 and net imports are above 0; high_net_imports exactly where net imports are 25% of demand or more; net_import_data_missing exactly where there is no net import figure')
def _():
    return [f"{tag(r)}: warnings {r['warnings']!r}, expected {warned(r)!r} (factor {r['operational_kg_co2e_per_kwh']}, net imports {r['net_imports_pct_of_demand']})"
            for r in ROWS if r['warnings'] != warned(r)]

@check('losses: share of supply = World Bank rate x (1 - net import share) for net importers, the World Bank rate otherwise')
def _():
    out = []
    for r in ROWS:
        if r['td_loss_pct_of_supply'] == '': continue
        L, S = num(r['td_loss_rate_pct_wb']), num(r['td_loss_pct_of_supply'])
        if not 0 <= S <= L + 0.0051 or S >= 100: out.append(f'{tag(r)}: share of supply {S} vs rate {L}'); continue
        src = BY.get((r['iso3'], int(r['td_loss_rate_year_wb'])))   # generation and imports are taken from the loss rate's year
        if src is None: continue                                    # a loss year before 2000 has no row to recompute from
        ni = num(src['net_imports_pct_of_demand'])
        want = L * (1 - ni / 100) if ni and ni > 0 else L
        tol = 0.0051 * 2 + L * 0.00051
        if abs(S - want) > tol: out.append(f'{tag(r)}: share of supply {S}, rate {L} and net imports {ni}% give {want:.2f}')
    return out

def loss_part(name, col, base):
    @check(name)
    def _():
        out = []
        for r in ROWS:
            if r[col] == '': continue
            S, b = num(r['td_loss_pct_of_supply']), num(r[base])
            want = b * k(S)
            tol = T5 + T5 * k(S) + b * 0.0051 * 100 / (100 - S) ** 2 + EPS    # rounding of the result, of the factor and of S
            if abs(num(r[col]) - want) > tol: out.append(f'{tag(r)}: {col} {r[col]}, {base} {r[base]} x {S} / (100 - {S}) = {want:.5f}')
        return out
loss_part('losses, generation part = operational factor x S / (100 - S)', 'td_loss_kg_co2e_per_kwh_consumed', 'operational_kg_co2e_per_kwh')
loss_part('losses, upstream part = upstream factor x S / (100 - S)', 'td_loss_upstream_kg_co2e_per_kwh_consumed', 'upstream_kg_co2e_per_kwh')

@check('losses, total = generation part + upstream part, digit for digit (GHG Protocol Scope 3 guidance, formula 3.3: life-cycle factor)')
def _():
    return [f"{tag(r)}: total {r['td_loss_total_kg_co2e_per_kwh_consumed']}" for r in ROWS if r['td_loss_total_kg_co2e_per_kwh_consumed'] != ''
            and rd(num(r['td_loss_kg_co2e_per_kwh_consumed']) + num(r['td_loss_upstream_kg_co2e_per_kwh_consumed']), 5) != rd(num(r['td_loss_total_kg_co2e_per_kwh_consumed']), 5)]

@check('government figures: value, gas, source, terms and reuse appear together; licence names the exception')
def _():
    out = []
    OFF = ['official_kg_per_kwh', 'official_gas', 'official_source', 'official_terms', 'official_reuse']
    for r in ROWS:
        n = sum(r[c] != '' for c in OFF)
        if n not in (0, len(OFF)): out.append(f'{tag(r)}: {n} of {len(OFF)} government columns filled')
        if r['official_reuse'] not in ('', 'open', 'cite_only'): out.append(f"{tag(r)}: official_reuse {r['official_reuse']!r}")
        if ('except official_kg_per_kwh' in r['licence']) != (r['official_reuse'] == 'cite_only'): out.append(f"{tag(r)}: licence {r['licence']!r} with official_reuse {r['official_reuse']!r}")
    return out

@check('validation files: each estimate is the main file\'s figure for that country and year, and each gap is recomputed')
def _():
    out = []
    for v in VAL:
        r = BY[(v['iso3'], int(v['year']))] if (v['iso3'], int(v['year'])) in BY else BY[(v['iso3'], int(v['year']) - 1)]
        est = num(r['operational_kg_co2_per_kwh'] if v['gas'] == 'CO2' else r['operational_kg_co2e_per_kwh'])
        if abs(est - num(v['estimate'])) > 0.5e-4 + EPS: out.append(f"{v['iso3']}: estimate {v['estimate']}, main file {est}")
        if v['gap_pct'] != '':
            gap = (est - num(v['official_same_basis'])) / num(v['official_same_basis']) * 100
            if abs(gap - num(v['gap_pct'])) > 0.11: out.append(f"{v['iso3']}: gap {v['gap_pct']}, recomputed {gap:.1f}")
    for e in EEA:
        r = BY[(e['iso3'], int(e['year']))]
        if round(num(r['operational_kg_co2e_per_kwh']) * 1000) != int(e['estimate_g']): out.append(f"EEA {e['iso3']} {e['year']}: estimate {e['estimate_g']}")
        if e['gap_pct'] != '' and (e['within_range'] == 'yes') != (abs(num(e['gap_pct'])) <= num(e['uncertainty_pct'])): out.append(f"EEA {e['iso3']} {e['year']}: within_range {e['within_range']}")
    return out


# ---------------------------------------------------------------- 3. worked cases, as a user would do them
def cases():
    """Spain (exporter, the README's example), the largest importer and exporter with a loss figure, and a country with none."""
    have = [r for r in LATEST.values() if r['td_loss_pct_of_supply'] != '' and r['net_imports_pct_of_demand'] != '']
    imp = max(have, key=lambda r: num(r['net_imports_pct_of_demand'])); exp = min(have, key=lambda r: num(r['net_imports_pct_of_demand']))
    blank = LATEST.get('TWN') if LATEST.get('TWN', {}).get('td_loss_pct_of_supply') == '' else next(r for r in LATEST.values() if r['td_loss_pct_of_supply'] == '')
    return [('Spain 2025', BY[('ESP', 2025)]), ('largest net importer', imp), ('largest net exporter', exp), ('no loss figure', blank)]

@check('worked cases: 1,000 MWh metered in four countries, Scope 2 and both Scope 3 category 3 lines')
def _():
    out, lines = [], []
    for lab, r in cases():
        kwh = 1_000_000; op, up = num(r['operational_kg_co2e_per_kwh']), num(r['upstream_kg_co2e_per_kwh'])
        s2, s3up = kwh * op / 1000, kwh * up / 1000
        if r['td_loss_pct_of_supply'] == '':
            if any(r[c] != '' for c in LOSS_COLS): out.append(f'{tag(r)}: partly filled loss columns')
            lines.append(f"    {lab}: {r['country']} {r['year']}: Scope 2 {s2:,.1f} t; upstream {s3up:,.1f} t; grid losses: no figure published (blank, not zero)")
            continue
        S = num(r['td_loss_pct_of_supply']); by_hand = kwh * (op + up) * k(S) / 1000; col = kwh * num(r['td_loss_total_kg_co2e_per_kwh_consumed']) / 1000
        if abs(by_hand - col) > kwh / 1000 * (2 * T5 + 2 * T5 * k(S) + (op + up) * 0.0051 * 100 / (100 - S) ** 2): out.append(f'{tag(r)}: by hand {by_hand:.2f} t, column {col:.2f} t')
        if not S < 100 or col < 0: out.append(f'{tag(r)}: impossible loss figure')
        lines.append(f"    {lab}: {r['country']} {r['year']}: Scope 2 {s2:,.1f} t; upstream {s3up:,.1f} t; losses {S}% of supply (World Bank {r['td_loss_rate_pct_wb']}% of own generation, "
                     f"net imports {r['net_imports_pct_of_demand']}% of demand) = {col:,.2f} t from the column, {by_hand:,.2f} t by hand")
    CASES.extend(lines)
    return out


# ---------------------------------------------------------------- 4. the documents say what the data say
if not PKG:
    README = open(os.path.join(ROOT, 'README.md'), encoding='utf-8').read()
    DEFS = open(os.path.join(ROOT, 'DEFINITIONS.md'), encoding='utf-8').read() if os.path.exists(os.path.join(ROOT, 'DEFINITIONS.md')) else ''
    CFF = open(os.path.join(ROOT, 'CITATION.cff'), encoding='utf-8').read()
    def section(title):
        m = re.search(r'^## ' + re.escape(title) + r'\n(.*?)(?=^## |\Z)', README, re.M | re.S)
        return m.group(1) if m else ''
    def need(out, text, where, what):
        if text not in where: out.append(f'{what}: expected to read {text!r}')
    def minus(x): return ('−' if x < 0 else '') + f'{abs(x):.1f}'

    @check('DEFINITIONS.md: an entry for every column of all three files, and none for columns that do not exist')
    def _():
        out = []
        for title, cols in (('grid-operational-estimates', COLS), ('validation', list(VAL[0])), ('validation-eea', list(EEA[0]))):
            m = re.search(r'^## `?' + re.escape(title) + r'`?\n(.*?)(?=^## |\Z)', DEFS, re.M | re.S)
            have = [c for row in re.findall(r'^\| (`[^|]+) \|', m.group(1) if m else '', re.M) for c in re.findall(r'`([a-z0-9_]+)`', row)]
            out += [f'{title}: no definition for {c}' for c in cols if c not in have] + [f'{title}: defines {c}, not in the file' for c in have if c not in cols]
            out += [f'{title}: {c} defined twice' for c in set(have) if have.count(c) > 1]
        return out

    @check('README columns table: names every column of the main file, and no other')
    def _():
        named = [c for row in re.findall(r'^\| (`[^|]+) \|', section('Columns'), re.M) for c in re.findall(r'`([a-z0-9_]+)`', row)]
        return [f'not in the table: {c}' for c in COLS if c not in named] + [f'in the table, not in the file: {c}' for c in named if c not in COLS]

    @check('README files table and headline: file names, rows, columns, countries, latest years')
    def _():
        out = []; f = section('Files')
        need(out, f'| `data/grid-operational-estimates-{VER}.csv` | {len(ROWS):,} | One row per country and year, 2000–2025, {len(COLS)} columns |', f, 'main file row')
        need(out, f'| `data/validation-{VER}.csv` | {len(VAL)} |', f, 'validation row'); need(out, f'| `data/validation-eea-{VER}.csv` | {len(EEA)} |', f, 'EEA row')
        yrs = [int(r['year']) for r in LATEST.values()]
        need(out, f'**{len(LATEST)} countries and territories, from 2000 to 2025**', README, 'headline')
        need(out, f'2025 for {yrs.count(2025)} countries, 2024 for {yrs.count(2024)} and earlier for {sum(y < 2024 for y in yrs)}', README, 'latest years')
        stale = sorted(set(re.findall(r'(?:estimates|validation|validation-eea)-(\d+\.\d+\.\d+)\.csv', README)) - {VER})
        if stale: out.append(f'file names of other versions: {stale}')
        return out

    @check('README table of 20 large economies: every figure is the latest row in the data')
    def _():
        out = []; names = {r['country']: r for r in LATEST.values()}
        alias = {'South Africa': 'ZAF', 'Türkiye': 'TUR', 'South Korea': 'KOR', 'United States': 'USA', 'United Kingdom': 'GBR', 'Viet Nam': 'VNM'}
        rows = re.findall(r'^\| ([^|]+) \| (\d{4}) \| ([\d.]+) \| ±(\d+)% \| ([\d.]+) \| ([\d.]+) \| ([^|]*)\|$', section('Latest figures for 20 large economies'), re.M)
        if len(rows) != 20: out.append(f'{len(rows)} rows parsed, expected 20')
        for name, y, op, unc, up, lc, gov in rows:
            r = LATEST.get(alias.get(name.strip())) or names.get(name.strip())
            if not r: out.append(f'{name}: not found'); continue
            got = (r['year'], rd(num(r['operational_kg_co2e_per_kwh']), 3), r['uncertainty_pct'], rd(num(r['upstream_kg_co2e_per_kwh']), 3), rd(num(r['lifecycle_ember_kg_co2e_per_kwh']), 3))
            if got != (y, op, unc, up, lc): out.append(f'{name}: table {(y, op, unc, up, lc)}, data {got}')
            if gov.strip() and r['official_kg_per_kwh'] != '' and rd(num(r['official_kg_per_kwh']), 3) not in gov: out.append(f"{name}: government {gov.strip()!r}, data {r['official_kg_per_kwh']}")
            if bool(gov.strip()) != (r['official_kg_per_kwh'] != ''): out.append(f'{name}: government figure shown {bool(gov.strip())}, in data {r["official_kg_per_kwh"] != ""}')
        return out

    @check('README accuracy figures: recomputed from both validation files')
    def _():
        out = []; a = section('Accuracy'); top = README.split('## Latest figures')[0]
        sc = [v for v in VAL if v['comparison'] != 'flag' and v['gap_pct'] != '']; g = [num(v['gap_pct']) for v in sc]; ab = sorted(abs(x) for x in g)
        worst = max(sc, key=lambda v: abs(num(v['gap_pct'])))
        cname = {r['iso3']: r['country'] for r in ROWS}
        need(out, f'all {len(VAL)} national government grid factors', a, 'count of government factors')
        need(out, f'**{len(sc)} that compare like for like**', a, 'scored count')
        need(out, f'| {st.median(ab):.1f}% | {st.mean(ab):.1f}% | {ab[int(len(ab) * .8)]:.1f}% | {ab[-1]:.1f}% ({cname[worst["iso3"]]}) | {minus(st.mean(g))}% |', a, 'accuracy row')
        need(out, f'the typical gap is **{st.median(ab):.1f}%** (80% within {ab[int(len(ab) * .8)]:.1f}%, largest {ab[-1]:.1f}%)', top, 'headline accuracy')
        flagged = sum(v['comparison'] == 'flag' for v in VAL); grams = sum(v['comparison'] != 'flag' and v['gap_pct'] == '' for v in VAL)
        words = {9: 'Nine', 8: 'Eight', 10: 'Ten', 2: 'Two', 1: 'One', 3: 'Three'}
        need(out, f'{words.get(flagged, flagged)} factors use a boundary that cannot be converted', a, 'flagged count')
        need(out, f'{words.get(grams, grams)} below 0.05 kg/kWh are compared in grams', a, 'compared in grams')
        inside = sum(abs(num(v['gap_pct'])) <= num(BY[(v['iso3'], int(v['year']))]['uncertainty_pct']) for v in sc)
        e = {}
        for yr in ('2023', '2010'):
            s = [x for x in EEA if x['year'] == yr and x['gap_pct'] != '']; ag = sorted(abs(num(x['gap_pct'])) for x in s)
            e[yr] = (len(s), st.median(ag), ag[int(len(ag) * .8)], st.median([num(x['gap_pct']) for x in s]), sum(x['within_range'] == 'yes' for x in s))
        need(out, f'For 2023, across {e["2023"][0]} countries above 60 g/kWh, the median gap is **{e["2023"][1]:.1f}%** (80% within {e["2023"][2]:.1f}%) and our figures lean {abs(e["2023"][3]):.1f}% lower', a, 'EEA 2023')
        need(out, f'For 2010 the median gap is **{e["2010"][1]:.1f}%**', a, 'EEA 2010')
        need(out, f'All {inside} like-for-like government factors and {e["2023"][4]} of the {e["2023"][0]} EEA figures fall inside the range each row gives', a, 'inside range')
        if inside != len(sc): out.append(f'only {inside} of {len(sc)} scored government factors are inside their range')
        need(out, f'the typical gap is {e["2023"][1]:.1f}% for 2023 and {e["2010"][1]:.1f}% for 2010', top, 'headline EEA')
        esp = next(v for v in VAL if v['iso3'] == 'ESP')
        need(out, f"Spain's government factor ({num(esp['official']):.3f}) is within {abs(num(esp['gap_pct'])):.1f}% of our measured figure", a, 'Spain comparison')
        return out

    @check('README imports and exports: counts and shares are the latest rows in the data')
    def _():
        out = []; s = section('Imports and exports'); ni = {i: num(r['net_imports_pct_of_demand']) for i, r in LATEST.items() if r['net_imports_pct_of_demand'] != ''}
        need(out, f'{sum(v > 20 for v in ni.values())} countries imported more than a fifth', s, 'importers over a fifth')
        words = {4: 'Four', 5: 'Five', 6: 'Six', 7: 'Seven', 8: 'Eight'}; n = sum(v < -20 for v in ni.values())
        need(out, f'{words.get(n, n)} exported more than a fifth', s, 'exporters over a fifth')
        names = {r['country']: i for i, r in LATEST.items()}; names['Hong Kong'] = 'HKG'
        quoted = re.findall(r'([A-Z][A-Za-z ]+?) \((\d+)%\)', s)
        if len(quoted) < 5: out.append(f'only {len(quoted)} importer examples parsed')
        for name, pct in quoted:        # the column is published to 0.1, so a whole-number quote may differ from it by up to 0.55
            iso = names.get(name.strip())
            if not iso: out.append(f'{name}: country not found')
            elif abs(ni[iso] - int(pct)) > 0.551 or ni[iso] <= 20: out.append(f'{name}: README {pct}%, data {ni[iso]}%')
        for iso in ('LAO', 'PRY', 'SWE'):
            if not ni[iso] < -20: out.append(f'{iso} is named as exporting over a fifth; data {ni[iso]}')
        return out

    @check('README grid losses: worked example, importer example, high-loss examples and coverage counts')
    def _():
        out = []; s = section('Grid losses'); e = BY[('ESP', 2025)]; S = e['td_loss_pct_of_supply']
        if num(e['net_imports_pct_of_demand']) >= 0 or S != e['td_loss_rate_pct_wb']: out.append('Spain 2025 is no longer a net exporter with S = L')
        need(out, f"For Spain in 2025 (a net exporter, so S = L = {S}%): generation part {num(e['operational_kg_co2e_per_kwh']):g} × {S} / {100 - num(S):.2f} = {e['td_loss_kg_co2e_per_kwh_consumed']}; "
                  f"upstream part {e['upstream_kg_co2e_per_kwh']} × {S} / {100 - num(S):.2f} = {e['td_loss_upstream_kg_co2e_per_kwh_consumed']}; total {e['td_loss_total_kg_co2e_per_kwh_consumed']} kg CO2e per kWh consumed", s, 'Spain example')
        b = BY[('BEN', 2024)]
        need(out, f"Benin's 2024 rate is {num(b['td_loss_rate_pct_wb']):.1f}% of its own generation", s, 'Benin rate'); need(out, f"{num(b['td_loss_pct_of_supply']):.1f}% of what the grid carries", s, 'Benin share')
        need(out, f"Iraq (about {num(BY[('IRQ', 2024)]['td_loss_rate_pct_wb']):.0f}% in 2024) and the Republic of the Congo (about {num(BY[('COG', 2024)]['td_loss_rate_pct_wb']):.0f}%)", s, 'high-loss examples')
        never = len(LATEST) - len({r['iso3'] for r in ROWS if r['td_loss_pct_of_supply'] != ''}); now = sum(r['td_loss_pct_of_supply'] == '' for r in LATEST.values())
        need(out, f'no loss rate for {never} of the {len(LATEST)} countries and territories', s, 'countries never covered'); need(out, f'in the latest year {now} have none', s, 'countries without a figure in the latest year')
        for iso in ('TWN', 'PRI', 'XKX'):
            if LATEST[iso]['td_loss_pct_of_supply'] != '': out.append(f'{iso} is named as having no loss figure but has one')
        return out

    @check('README method, ranges, limits and licences: counts and figures recomputed from the data')
    def _():
        out = []
        shift = max(abs(num(r['operational_kg_co2e_ar6_per_kwh']) / num(r['operational_kg_co2e_per_kwh']) - 1) * 100 for r in LATEST.values() if num(r['operational_kg_co2e_per_kwh']) > 0)
        need(out, 'moves no country\'s factor by more than 0.1%', section('Gases and warming potentials'), 'AR6 sentence')
        if shift > 0.1: out.append(f'AR6 moves a latest-year factor by {shift:.2f}%, README says no more than 0.1%')
        measured = sum('eurostat' in r['rate_basis'] for r in LATEST.values())
        need(out, f'**Measured rates, {measured} European countries**', section('Method'), 'measured countries'); need(out, f'For {measured} European countries the plant emission rates are **measured**', README, 'measured countries, headline')
        gov = [abs(num(v['gap_pct'])) for v in VAL if v['comparison'] != 'flag' and v['gap_pct'] != '' and not BY[(v['iso3'], int(v['year']))]['flags']]
        un = sorted(gov + [abs(num(x['gap_pct'])) for x in EEA if x['year'] == '2023' and x['gap_pct'] != '' and not x['flags']])
        within = un[-(-len(un) * 8 // 10) - 1]            # the smallest gap that at least 80% of the comparisons are within
        need(out, f'80% of the {len(un)} unflagged comparisons (government and EEA) fall within {within:.1f}%', section('Accuracy'), 'how the ranges are set')
        if within > 17: out.append(f'80% of unflagged comparisons are within {within:.1f}%, wider than the 17% range')
        lim = section('Known limits'); eg = {(x['iso3'], x['year']): num(x['gap_pct']) for x in EEA if x['gap_pct'] != ''}
        need(out, f"(Belgium −{abs(eg[('BEL', '2023')]):.0f}%, Lithuania −{abs(eg[('LTU', '2023')]):.0f}%)", lim, 'EEA gaps for gas-heavy grids')
        need(out, f"the modelled coal rate is {int(LATEST['MYS']['coal_rate_g']):,} g/kWh", lim, 'Malaysia coal rate'); need(out, f"the measured one is {int(LATEST['BGR']['coal_rate_g']):,} g", lim, 'Bulgaria coal rate')
        words = {10: 'Ten', 11: 'Eleven', 12: 'Twelve'}; op = sum(v['official_reuse'] == 'open' for v in VAL); co = sum(v['official_reuse'] == 'cite_only' for v in VAL)
        lic = section('Sources and licences')
        need(out, f'{words.get(op, op)} publishers allow reuse with credit', lic, 'open publishers'); need(out, f'For the other {co} we found no open licence', lic, 'cite-only publishers')
        return out

    @check('README warnings and measured rate years: counts, countries and examples recomputed from the data')
    def _():
        out = []; w = [r for r in ROWS if r['warnings']]
        has = lambda r, k: k in r['warnings'].split(';')
        nz = [r for r in ROWS if has(r, 'near_zero_factor_net_importer')]; hi = [r for r in ROWS if has(r, 'high_net_imports')]
        names = sorted({r['country'] for r in nz}); both = sum(has(r, 'near_zero_factor_net_importer') and has(r, 'high_net_imports') for r in ROWS)
        imp = section('Imports and exports'); lso, cod, lux, bwa = (BY[k] for k in (('LSO', 2024), ('COD', 2024), ('LUX', 2025), ('BWA', 2024)))
        need(out, f"the factor is under {NEAR_ZERO_KG} kg CO2e per kWh while net imports are above zero. It marks {len(nz)} country-years in {len(names)} countries: {', '.join(names[:-1])} and {names[-1]}.", imp, 'near-zero rows')
        need(out, f"net imports are {IMPORT_WARN_PCT}% of demand or more, whatever the factor. It marks {len(hi)} country-years in {len({r['iso3'] for r in hi})} countries, {sum(has(r, 'high_net_imports') for r in LATEST.values())} of them in their latest year.", imp, 'high-import rows')
        miss = [r for r in ROWS if has(r, 'net_import_data_missing')]; per = {}
        for r in miss: per.setdefault(r['country'], []).append(int(r['year']))
        need(out, f"In all, {len(w) - len(miss)} country-years carry one or both of the first two warnings ({both} carry both), and {len(miss)} others carry the third.", imp, 'rows with a warning')
        span = {}
        for c, ys in per.items():
            if len(ys) != max(ys) - min(ys) + 1: out.append(f'{c}: the years with no net import figure are not one unbroken run; the README sentence needs rewriting')
            span.setdefault((min(ys), max(ys)), []).append(c)
        join = lambda cs: ', '.join(sorted(cs)[:-1]) + ' and ' + sorted(cs)[-1] if len(cs) > 1 else cs[0]
        txt = [f"{a if a == b else f'{a} to {b}'} for {join(cs)}" for (a, b), cs in sorted(span.items())]
        need(out, f"It marks {len(miss)} country-years in {len(per)} countries and territories: {', and '.join(txt)}.", imp, 'rows with no net import figure')
        lat = [r['country'] for r in LATEST.values() if has(r, 'net_import_data_missing')]
        need(out, f"It is on the latest row of {len(lat)} of the {len(per)}: {join(lat)}.", imp, 'latest rows with no net import figure')
        need(out, f"Lesotho's 2024 factor is {num(lso['operational_kg_co2e_per_kwh']):.0f} with net imports at {lso['net_imports_pct_of_demand']}% of demand, and the 2024 factor of Congo (DRC) is {cod['operational_kg_co2e_per_kwh']} with {cod['net_imports_pct_of_demand']}%", imp, 'Lesotho and Congo (DRC) examples')
        need(out, f"Luxembourg's 2025 factor is {lux['operational_kg_co2e_per_kwh']} with net imports at {lux['net_imports_pct_of_demand']}% of demand", imp, 'Luxembourg example')
        need(out, f"Botswana's 2024 factor is {bwa['operational_kg_co2e_per_kwh']} with {bwa['net_imports_pct_of_demand']}%", imp, 'Botswana example')
        for r, k in ((lso, 'near_zero_factor_net_importer'), (cod, 'near_zero_factor_net_importer'), (lux, 'high_net_imports'), (bwa, 'high_net_imports')):
            if not has(r, k): out.append(f'{tag(r)} is a README example of {k} but does not carry it')
        if has(lux, 'near_zero_factor_net_importer') or has(bwa, 'near_zero_factor_net_importer'): out.append('Luxembourg or Botswana is given as a factor that is not near zero, but carries that warning')
        d = [my - int(r['year']) for r in ROWS for _, my in rate_years(r)]
        same, early, late = sum(x == 0 for x in d), sum(x < 0 for x in d), sum(x > 0 for x in d)
        e25 = sum(my < int(r['year']) == 2025 for r in ROWS for _, my in rate_years(r))
        need(out, f"the row's own year for {same:,} of the {len(d):,} measured fuel rates, an earlier year for {early:,} ({e25} of them rows for 2025) and a later year for {late:,}", section('Method'), 'measured rate years')
        gap = DEFS[DEFS.index('**Measured rates from a later year.**'):]; gap = gap[:gap.index('\n- **')]
        long = {'Bosnia Herzegovina': 'Bosnia and Herzegovina'}; want, have = {}, {}
        for r in ROWS:
            for f, my in rate_years(r):
                if my > int(r['year']): want.setdefault(long.get(r['country'], r['country']), set()).add(f"{f} {r['year']} from {my}")
        for c, cases in re.findall(r'([A-Z][A-Za-z ]+?) \(((?:(?:coal|gas|oil) \d{4} from \d{4}(?:, )?)+)\)', gap):
            have.setdefault(c, set()).update(cases.split(', '))
        if have != want:
            out.append('DEFINITIONS.md list of rates from a later year differs from the data: ' + '; '.join(
                f"{c}: listed {sorted(have.get(c, []))}, data {sorted(want.get(c, []))}" for c in sorted(set(have) | set(want)) if have.get(c) != want.get(c)))
        need(out, f'The {late} are:', gap, 'DEFINITIONS.md count of rates from a later year')
        if max(d) > 2 or min(d) < -2: out.append('a measured rate is more than two years from its row; DEFINITIONS.md says never')
        last = {}
        for r in ROWS:
            if r['measured_rate_years']: last[r['iso3']] = (r['country'], int(r['year']))
        gone = sorted((c, y) for i, (c, y) in last.items() if 'eurostat' not in LATEST[i]['rate_basis'])
        short = {'United Kingdom': 'the United Kingdom'}
        txt = [f"{short.get(c, c)} ({'rows ' if n == 0 else ''}to {y})" for n, (c, y) in enumerate(gone)]
        need(out, f"{['No', 'One', 'Two', 'Three', 'Four', 'Five'][len(gone)]} more have measured rates in earlier years only: {', '.join(txt[:-1])} and {txt[-1]}.", section('Method'), 'countries measured in earlier years only')
        note = re.search(r'^\*\*' + re.escape(VER) + r' \(.*$', section('Updates'), re.M)
        if note and VER == '1.4.3':
            need(out, f'marks {len(nz)} country-years where the factor is under {NEAR_ZERO_KG} while net imports are above zero, and {len(hi)} where net imports are {IMPORT_WARN_PCT}% of demand or more, and {len(miss)} that have no net import figure', note.group(0), 'version note: warned rows')
            need(out, f'{early + late:,} of the {len(d):,} come from another year than the row\'s, {late:,} of them a later one', note.group(0), 'version note: measured rate years')
        return out

    ACK = ("Reviewed by Be Green My Friend (BGMF), methodological reviewer and early implementation partner for this dataset. "
           "BGMF's review led to the corrected grid-loss formula in version 1.4.1, the upstream part of grid losses in version 1.4.2, "
           "and the import warnings and measured-rate years in version 1.4.3. The review represents a technical and methodological review "
           "from an implementation perspective. It does not constitute certification or independent assurance of the dataset, and any "
           "remaining errors are the responsibility of GreenCalculus.")
    @check('acknowledgement: the wording BGMF approved on 24 December 2026, word for word')
    def _():
        out = []; need(out, ACK, section('Acknowledgement'), 'README acknowledgement')
        need(out, 'Import warnings and measured-rate years added after review by Be Green My Friend (BGMF).', section('Updates'), 'version note credit')
        return out

    @check('version: build, validation, descriptor, citation file, README citation and version note all say the same')
    def _():
        out = []; v = re.search(r"VER = '([\d.]+)'", open(os.path.join(ROOT, 'scripts', 'validate.py')).read()).group(1)
        if v != VER: out.append(f'validate.py says {v}')
        if DP['version'] != VER: out.append(f'datapackage.json says {DP["version"]}')
        need(out, f'version: "{VER}"', CFF, 'CITATION.cff'); need(out, f'(Version {VER}) [Data set]', README, 'README citation'); need(out, f'version   = {{{VER}}}', README, 'README BibTeX')
        note = re.search(r'^\*\*' + re.escape(VER) + r' \((\d+ \w+ \d{4})\)\.\*\* (.*)$', section('Updates'), re.M)
        if not note: out.append(f'no version note for {VER} under Updates'); return out
        have = [r for r in LATEST.values() if r['td_loss_kg_co2e_per_kwh_consumed'] not in ('', '0.0')]
        add = st.median(num(r['td_loss_upstream_kg_co2e_per_kwh_consumed']) / num(r['td_loss_kg_co2e_per_kwh_consumed']) * 100 for r in have)
        if VER == '1.4.2': need(out, f'the upstream part adds a median of {add:.0f}%', note.group(2), 'version note: size of the upstream part')
        months = 'January February March April May June July August September October November December'.split()
        d, m, y = note.group(1).split(); iso = f'{y}-{months.index(m) + 1:02d}-{int(d):02d}'
        need(out, f'date-released: "{iso}"', CFF, 'CITATION.cff release date (from the README version note)')
        if PUBLISH:
            doi = re.search(r'Version ' + re.escape(VER) + r' is (10\.5281/zenodo\.\d+)', README)
            if not doi: out.append(f'README does not give the version DOI for {VER}')
            elif not re.search(r'value: "' + re.escape(doi.group(1)) + r'"\n\s+description: "Version ' + re.escape(VER), CFF): out.append(f'CITATION.cff does not list {doi.group(1)} as version {VER}')
        return out


# ---------------------------------------------------------------- report
print(f'release check, version {VER}, {"download in " + PKG if PKG else "repository"}: {len(ROWS):,} rows, {len(COLS)} columns')
for p in passed: print('  ok  ', p)
for c in CASES: print(c)
if problems:
    print('\nFAILED:'); print('\n'.join('  ' + p for p in problems)); sys.exit(1)
print(f'\nall {len(passed)} checks passed')
