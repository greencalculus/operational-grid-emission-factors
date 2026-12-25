"""Build: operational grid emission factors for every country and year Ember covers, 2000-2025.
Inputs (file names and sha256 in inputs/sources.json): Ember release_generation_yearly_global.csv (CC BY 4.0),
eGRID 2023 rev2 metric (public domain), GEM GCPT July 2026 + GOGPT Aug 2026 (CC BY 4.0).
Writes data/grid-operational-estimates-<ver>.csv; run validate.py next."""
import openpyxl, csv, json, os, statistics as st
from collections import defaultdict
VER = '1.4.3'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = os.path.join(ROOT, 'inputs')
OUTD = os.path.join(ROOT, 'data'); os.makedirs(OUTD, exist_ok=True)
R = os.environ.get('GRIDOP_RAW', os.path.join(ROOT, 'raw')) + os.sep  # downloaded inputs, see inputs/sources.json
EMBER = os.path.join(os.environ.get('GRIDOP_RAW', os.path.join(ROOT, 'raw')), 'ember_release_generation_yearly_global_2026-12-01.csv')  # Ember in-place reissue of 1 Dec 2026 (Last-Modified 2026-12-01T19:21:39Z), the file MB cites since v2026.342
YEARS = range(2000, 2026)
GWP = {'CH4': 28, 'N2O': 265}  # AR5, as eGRID
# AR6 GWP100 (IPCC AR6 WG1 Table 7.15): fossil CH4 29.8, non-fossil CH4 27.0 (biomass plants), N2O 273 (v1.4.0)
GWP6 = {'CH4_fossil': 29.8, 'CH4_bio': 27.0, 'N2O': 273}
# Upstream (well-to-tank) per unit of combustion, DEFRA/DESNZ 2026 (OGL v3), gross CV, read 20 Dec 2026:
WTT_RATIO = {'coal': 0.05629 / 0.32247,   # 'WTT- fuels'!D135 / 'Fuels'!D136 coal (electricity generation)
             'gas': 0.03021 / 0.18231,    # 'WTT- fuels'!D41 / 'Fuels'!D42 natural gas
             'oil': 0.05913 / 0.26813}    # 'WTT- fuels'!D81 / 'Fuels'!D82 fuel oil

# ---------- eGRID US measured rates
wb = openpyxl.load_workbook(R + 'egrid2023_data_metric_rev2.xlsx', read_only=True, data_only=True)
def sheet(n):
    it = wb[n].iter_rows(values_only=True); next(it); h = next(it); return {k: i for i, k in enumerate(h)}, it
_it = wb['US23'].iter_rows(values_only=True); next(_it); _h = next(_it); _v = next(_it)
us = {}
for k, v in zip(_h, _v): us.setdefault(k, v)  # header repeats some names (e.g. USGCH4RT): keep the first
assert abs(us['USCC2ERT'] - 1018.125612) < 1e-6 and abs(us['USGC2ERT'] - 408.2527008) < 1e-6, us['USCC2ERT']
EG = {'coal': (us['USCC2ERT'], us['USCCO2RT']), 'gas': (us['USGC2ERT'], us['USGCO2RT']), 'oil': (us['USOC2ERT'], us['USOCO2RT'])}
# v1.4.0: CH4 and N2O as shares of each fuel's CO2e rate (eGRID kg/MWh = g/kWh); every fuel rate, measured or modelled,
# is CO2e built with these same proportions, so splitting it back is exact
def _split(c):  # CH4 and N2O scaled (under 1%) so CO2 + 28 CH4 + 265 N2O = eGRID's published CO2e exactly
    k = (us[f'US{c}C2ERT'] - us[f'US{c}CO2RT']) / (GWP['CH4'] * us[f'US{c}CH4RT'] + GWP['N2O'] * us[f'US{c}N2ORT'])
    assert abs(k - 1) < 0.01, (c, k)  # coal 0.05%, gas 0.7%, oil 0.03%: rounding in the published rates
    return us[f'US{c}CH4RT'] * k / us[f'US{c}C2ERT'], us[f'US{c}N2ORT'] * k / us[f'US{c}C2ERT']
GASSPLIT = {k: _split(c) for k, c in (('coal', 'C'), ('gas', 'G'), ('oil', 'O'))}
for k, c in (('coal', 'C'), ('gas', 'G'), ('oil', 'O')):
    assert abs(us[f'US{c}CO2RT'] + GWP['CH4'] * us[f'US{c}CH4RT'] + GWP['N2O'] * us[f'US{c}N2ORT'] - us[f'US{c}C2ERT']) < 0.01 * us[f'US{c}C2ERT'], k
ix, it = sheet('PLNT23'); chp, bio = set(), [0, 0, 0, 0]
for r in it:
    if r[ix['CHPFLAG']] == 'Yes': chp.add(r[ix['ORISPL']])
    if r[ix['PLFUELCT']] == 'BIOMASS' and (r[ix['PLNGENAN']] or 0) > 0:
        bio[0] += r[ix['PLNGENAN']]; bio[1] += r[ix['PLCH4AN']] or 0; bio[2] += r[ix['PLN2OAN']] or 0; bio[3] += r[ix['PLHTIANT']] or 0
BIO = (bio[1] * GWP['CH4'] + bio[2] * GWP['N2O']) / bio[0]   # kg/MWh = g CO2e/kWh (PLCH4AN/PLN2OAN in kg)
BIO_CH4, BIO_N2O = bio[1] / bio[0], bio[2] / bio[0]            # g/kWh each (v1.4.0)
assert 5 < BIO < 40, BIO  # biogenic CO2 is outside the scopes
BIO_HR = bio[3] / bio[0] / 3.6          # kWh fuel per kWh electricity (PLHTIANT GJ / PLNGENAN MWh)
BIO_WTT = 7.92 * BIO_HR                  # g CO2e/kWh e: DEFRA 2026 'WTT- bioenergy'!D65 wood chips 0.00792 kg/kWh fuel (pellets D67 = 0.03744)
assert 2 < BIO_HR < 7, BIO_HR
CLS = {'CT': 'cc', 'CA': 'cc', 'CS': 'cc', 'CC': 'cc', 'GT': 'gt', 'ST': 'st', 'IC': 'ic'}
FU = lambda f: 'gas' if f == 'NG' else 'oil' if f in ('DFO', 'RFO', 'JF', 'KER', 'WO') else None
co2 = defaultdict(float); gen = defaultdict(float); cap = defaultdict(float)
ix, it = sheet('UNT23')
for r in it:
    c = CLS.get(r[ix['PRMVR']]); f = FU(r[ix['FUELU1']])
    if c and f and r[ix['ORISPL']] not in chp: co2[(f, c)] += r[ix['CO2AN']] or 0
ix, it = sheet('GEN23')
for r in it:
    c = CLS.get(r[ix['PRMVR']]); f = FU(r[ix['FUELG1']])
    if r[ix['PRMVR']] == 'CA' and not f: f = 'gas'
    if c and f and r[ix['ORISPL']] not in chp:
        gen[(f, c)] += max(r[ix['GENNTAN']] or 0, 0); cap[(f, c)] += r[ix['NAMEPCAP']] or 0
TECHRATE = {k: (co2[k] * 1000 / gen[k], gen[k] / (cap[k] * 8760)) for k in gen if gen[k] > 1e6}

# ---------- Ember
iso_name, gen_e, life = {}, defaultdict(dict), {}
for x in csv.DictReader(open(EMBER)):
    if x['Area type'] != 'Country or economy' or not x['ISO 3 code']: continue
    k = (x['ISO 3 code'], int(x['Year'])); iso_name[x['ISO 3 code']] = x['Area']
    if x['Generation (TWh)'] != '': gen_e[k][x['Electricity source']] = float(x['Generation (TWh)'])
    if x['Electricity source'] == 'Total generation' and x['Emissions intensity (gCO2e/kWh)'] != '':
        life[k] = float(x['Emissions intensity (gCO2e/kWh)'])
name2iso = {v: k for k, v in iso_name.items()}
name2iso.update({'Bermuda': 'BMU', 'Isle of Man': 'IMN', 'Macao': 'MAC', 'Palestine': 'PSE', 'Republic of the Congo': 'COG', 'Timor-Leste': 'TLS', 'Western Sahara': 'ESH'})

# ---------- GEM units -> fleet in service each year
def yr(v):
    try: return int(float(v))
    except (TypeError, ValueError): return None
def in_service(start, ret, y):
    return (start is None or start <= y) and (ret is None or ret > y)
coal_units = []
wc = openpyxl.load_workbook(R + 'Global-Coal-Plant-Tracker-July-2026.xlsx', read_only=True, data_only=True)['Units']
it = wc.iter_rows(values_only=True); h = next(it); cx = {k: i for i, k in enumerate(h)}
for r in it:
    name2iso.setdefault(r[cx['Country/Area']], r[cx['Country ISO 3']])
    if r[cx['Status']] not in ('operating', 'retired', 'mothballed'): continue
    try:
        w = float(r[cx['Capacity (MW)']]) * float(r[cx['Capacity factor']])
        rate = float(r[cx['Heat rate (Btu per kWh)']]) * 1055.056 * float(r[cx['Emission factor (kg of CO2 per TJ)']]) / 1e9  # g/kWh
    except (TypeError, ValueError): continue
    coal_units.append((r[cx['Country ISO 3']], yr(r[cx['Start year']]), yr(r[cx['Retired year']]), w, rate,
                       str(r[cx['CHP']]).lower().startswith('y')))
TECH = {'combined cycle': 'cc', 'ICCC': 'cc', 'ISCC': 'cc', 'gas turbine': 'gt', 'steam turbine': 'st', 'internal combustion': 'ic'}
go_units = []
wg = openpyxl.load_workbook(R + 'GOGPT-August-2026.xlsx', read_only=True, data_only=True)['Gas & Oil Units']
it = wg.iter_rows(values_only=True); h = next(it); gx = {k: i for i, k in enumerate(h)}
for r in it:
    if r[gx['Status']] not in ('operating', 'retired', 'mothballed'): continue
    t = TECH.get(r[gx['Turbine/Engine Technology']]); f0 = str(r[gx['Fuel']] or '').lower().split(',')[0]
    fu = 'gas' if 'fossil gas' in f0 else 'oil' if 'fossil liquids' in f0 else None
    i3 = name2iso.get(r[gx['Country/Area']])
    try: c = float(r[gx['Capacity (MW)']])
    except (TypeError, ValueError): continue
    if t and fu and i3:
        go_units.append((i3, fu, t, yr(r[gx['Start year']]), yr(r[gx['Retired year']]), c, str(r[gx['CHP']]).lower() == 'yes'))

def coal_rate(iso, y):
    def avg(i):
        n = d = 0
        for u in coal_units:
            if u[0] == i and in_service(u[1], u[2], y): n += u[3] * u[4]; d += u[3]
        return n / d if d else None
    c, ref = avg(iso), avg('USA')
    return (EG['coal'][0] * c / ref, 'gem') if c and ref else (EG['coal'][0], 'us_default')
def go_rate(iso, fu, y):
    n = d = 0
    for u in go_units:
        if u[0] == iso and u[1] == fu and in_service(u[3], u[4], y):
            tr = TECHRATE.get((fu, u[2]))
            if not tr and fu == 'oil' and ('gas', u[2]) in TECHRATE: tr = (EG['oil'][1], TECHRATE[('gas', u[2])][1])
            if tr: n += u[5] * tr[1] * tr[0]; d += u[5] * tr[1]
    co2e = EG[fu][0] / EG[fu][1]
    return (n / d * co2e, 'gem') if d else (EG[fu][0], 'us_default')
coal_by_iso = defaultdict(list); [coal_by_iso[u[0]].append(u) for u in coal_units]
go_by_iso = defaultdict(list); [go_by_iso[u[0]].append(u) for u in go_units]
coal_units_all = coal_units
def chp_share(iso, y):
    n = d = 0
    for u in coal_by_iso.get(iso, []):
        if in_service(u[1], u[2], y): d += u[3]; n += u[3] if u[5] else 0
    for u in go_by_iso.get(iso, []):
        if in_service(u[3], u[4], y): d += u[5]; n += u[5] if u[6] else 0
    return n / d if d else 0

# speed: restrict per-country scans
_cache = {}
def coal_rate_fast(iso, y):
    global coal_units
    k = (iso, y)
    if k not in _cache:
        sub = coal_by_iso.get(iso, []) + coal_by_iso.get('USA', [])
        coal_units = sub; _cache[k] = coal_rate(iso, y); coal_units = coal_units_all
    return _cache[k]
def go_rate_fast(iso, fu, y):
    global go_units
    saved = go_units; go_units = go_by_iso.get(iso, []); r = go_rate(iso, fu, y); go_units = saved; return r

# ---------- official factors (GreenCalculus API export, 20 Dec 2026: inputs/official_factors.json) and World Bank losses
off = {}
for fn in ('official_factors.json',):
    for F in json.load(open(os.path.join(H, fn)))['factors']:
        k = F.get('key') or F['factor']['key']; G = F['factor']
        if k.endswith('.electricity.location_based') and k.count('.') == 3 and k.split('.')[1].upper() not in off:
            ry = str(G.get('reference_year') or '2024'); y = int(''.join(c for c in ry if c.isdigit())[:4] or 2024)
            off[k.split('.')[1].upper()] = dict(value=G['value'], year=min(y, 2025), gas=G.get('gas'),
                                                 source=F['source']['id'], boundary=G.get('basis', ''))
# v1.4.1: World Bank loss rates by year (inputs/wb_td_losses.json, every reported year as the API returns it).
# 1.4.0 carried one 5-year average per country from the GreenCalculus API under a 'latest year' label.
WB_LOSS = json.load(open(os.path.join(H, 'wb_td_losses.json')))['series']
loss = {iso: {int(y): v for y, v in s.items()} for iso, s in WB_LOSS.items()}
LOSS_CARRY = 3   # a row with no loss figure for its own year takes the latest earlier year, at most 3 years back
def loss_for(iso, y):
    s = loss.get(iso, {})
    for yy in range(y, y - LOSS_CARRY - 1, -1):
        if yy in s: return s[yy], yy
    return None, None
def loss_latest(iso):
    s = loss.get(iso)
    if not s: return None, None
    y = max(s); return s[y], y

# ---------- reuse terms (v1.4.0): each official figure carries its publisher's terms; each estimate names its inputs and their licences
OL = json.load(open(os.path.join(H, 'official_licences.json'), encoding='utf-8'))['sources']
def estimate_sources(cs, gs, os_, geo_src, up, has_loss):
    b = (cs, gs, os_)
    s = ['Ember Yearly Electricity Data (CC BY 4.0)', 'EPA eGRID2023 (US public domain)']
    if 'gem' in b[0]: s.append('GEM Global Coal Plant Tracker (CC BY 4.0)')
    if 'gem' in b[1] or 'gem' in b[2]: s.append('GEM Global Oil and Gas Plant Tracker (CC BY 4.0)')
    if any(x.startswith(('eurostat', 'oil_shale_eurostat')) for x in b):
        s += ['Eurostat energy balances (CC BY 4.0)', 'EU Regulation 2018/2066 Annex VI (EU reuse, Decision 2011/833/EU)']
    if b[2].startswith('oil_shale'): s.append('Plamus et al. 2011, doi:10.3176/oil.2011.1S.04 (one value, cited)')
    if geo_src == 'NZL': s.append('NZ Greenhouse Gas Inventory 1990-2024 (CC BY 4.0)')
    elif geo_src and geo_src != 'USA': s.append('ESMAP Technical Report 009/16 (CC BY 3.0 IGO)')
    if up: s.append('DESNZ 2026 conversion factors, well-to-tank (OGL v3)')
    if has_loss: s.append('World Bank EG.ELC.LOSS.ZS (CC BY 4.0)')
    return '; '.join(s)

# ---------- geothermal: direct CO2e from reservoir gas (v1.1.0)
GEO = json.load(open(os.path.join(H, 'geothermal_rates.json'), encoding='utf-8'))
def geo_rate(iso):
    if iso in GEO and not iso.startswith('_'): return GEO[iso]['g'], iso
    if iso in GEO['_default_countries']: return GEO['_default']['g'], 'default'
    return 0.0, ''

# ---------- oil shale (v1.2.0): Ember files it under 'Other fossil', which we otherwise price as oil
# Plamus et al. (2011), Oil Shale 28(1S):113-126, doi:10.3176/oil.2011.1S.04: full-scale tests of Estonian oil shale
# in CFB boilers, 1.01 t CO2/MWh(e) for conventional fuel (range 0.95-1.12), carbonate CO2 included.
OIL_SHALE_G = 1010.0
OIL_SHALE = {'EST': (2000, 0.0),   # Narva and Auvere plants: Estonia's 'Other fossil' is oil shale
             'JOR': (2023, 0.86)}  # Attarat (CFB, from 2023): 'Other fossil' above Jordan's 2022 level of 0.86 TWh
def oil_rate(iso, y, of_twh, orr):
    if iso not in OIL_SHALE or y < OIL_SHALE[iso][0] or not of_twh: return orr, False
    shale = max(0.0, of_twh - OIL_SHALE[iso][1])
    return (shale * OIL_SHALE_G + (of_twh - shale) * orr) / of_twh, shale > 0

# ---------- measured fleet rates (v1.3.0): Eurostat energy balances, 41 European countries incl. Turkey and the
# Western Balkans. Fuel burnt (TJ) x (EU) 2018/2066 Annex VI factors / electricity produced; heat-and-power plants split by the
# GHG Protocol efficiency method. Built by scripts/step2c_eurostat.py into inputs/eurostat_rates.json. Replaces the modelled rate wherever it exists.
ES = json.load(open(os.path.join(H, 'eurostat_rates.json')))['rates']
def es_rate(iso, y, fu):
    r = ES.get(iso)
    if not r: return None, None
    for d in (0, -1, 1, -2, 2):          # nearest measured year; 2025 takes 2024
        v = r.get(str(y + d), {}).get(fu)
        if v:  # CO2 only from Eurostat x EU MRR factors; CH4 + N2O added with eGRID's measured CO2e/CO2 ratio per fuel
            k = 'coal' if fu in ('coal', 'oil_shale') else fu
            return v['g'] * EG[k][0] / EG[k][1], y + d   # v1.4.3: also the year the measurement is for
    return None, None
# v1.4.3: a generation-based factor says nothing about the electricity a country imports. Three warnings, all worked out
# from published columns so anyone can recompute them:
#   near_zero_factor_net_importer  published factor below NEAR_ZERO_KG while published net imports are above 0.
#                                  Not "exactly 0": 0.00001 misleads as much as 0, and a country's hydro years would
#                                  otherwise gain and lose the warning on a rounding digit.
#   high_net_imports               published net imports at least IMPORT_WARN_PCT of demand, whatever the factor.
#   net_import_data_missing        no net import figure, so neither test can be made. Without it a blank would mean both
#                                  "tested, nothing found" and "not known" (BGMF review, 24 December 2026).
# A row can carry the first two together, joined with ';' like `flags`; the third stands alone.
NEAR_ZERO_KG = 0.01
IMPORT_WARN_PCT = 25
def import_warnings(factor, ni):
    if ni == '' or ni is None: return 'net_import_data_missing'
    factor, ni = float(factor), float(ni)
    return ';'.join(w for w, on in (('near_zero_factor_net_importer', factor < NEAR_ZERO_KG and ni > 0),
                                    ('high_net_imports', ni >= IMPORT_WARN_PCT)) if on)

def dec(x, n=5):  # v1.4.0: plain decimals, never 8e-05, with the same digits round() gives
    t = f'{round(x, n):.{n}f}'.rstrip('0')
    return t + '0' if t.endswith('.') else t

# ---------- build rows
rows = []
for (iso, y), g in sorted(gen_e.items()):
    if y not in YEARS or not g.get('Total generation'): continue
    T = g['Total generation']
    cr, cs = coal_rate_fast(iso, y) if g.get('Coal') else (EG['coal'][0], 'n/a')
    gr, gs = go_rate_fast(iso, 'gas', y) if g.get('Gas') else (EG['gas'][0], 'n/a')
    orr, os_ = go_rate_fast(iso, 'oil', y) if g.get('Other fossil') else (EG['oil'][0], 'n/a')
    orr, shale = oil_rate(iso, y, g.get('Other fossil', 0), orr)
    if shale: os_ = 'oil_shale'
    ry = {}   # v1.4.3: year of each measured rate actually used
    m, my = es_rate(iso, y, 'coal')
    if m and g.get('Coal'): cr, cs, ry['coal'] = m, 'eurostat', my
    m, my = es_rate(iso, y, 'gas')
    if m and g.get('Gas'): gr, gs, ry['gas'] = m, 'eurostat', my
    m, my = es_rate(iso, y, 'oil_shale') if shale else es_rate(iso, y, 'oil')
    if m and g.get('Other fossil'): orr, os_, ry['oil'] = m, ('oil_shale_eurostat' if shale else 'eurostat'), my
    parts = {'Coal': cr, 'Gas': gr, 'Other fossil': orr, 'Bioenergy': BIO}
    geo_g, geo_src = geo_rate(iso)
    geo = g.get('Other renewables', 0) if geo_src else 0
    e = (sum(g.get(f, 0) * r for f, r in parts.items()) + geo * geo_g) / T
    eco2 = (sum(g.get(f, 0) * r * (EG[k][1] / EG[k][0]) for f, r, k in (('Coal', cr, 'coal'), ('Gas', gr, 'gas'), ('Other fossil', orr, 'oil'))) + geo * geo_g) / T
    fossil = sum(g.get(f, 0) for f in ('Coal', 'Gas', 'Other fossil')) / T
    FR = (('Coal', cr, 'coal'), ('Gas', gr, 'gas'), ('Other fossil', orr, 'oil'))
    ch4_f = sum(g.get(f, 0) * r * GASSPLIT[k][0] for f, r, k in FR) / T; ch4_b = g.get('Bioenergy', 0) * BIO_CH4 / T
    n2o = (sum(g.get(f, 0) * r * GASSPLIT[k][1] for f, r, k in FR) + g.get('Bioenergy', 0) * BIO_N2O) / T
    assert abs(eco2 + GWP['CH4'] * (ch4_f + ch4_b) + GWP['N2O'] * n2o - e) < 1e-6 * max(e, 1), (iso, y)
    e6 = eco2 + GWP6['CH4_fossil'] * ch4_f + GWP6['CH4_bio'] * ch4_b + GWP6['N2O'] * n2o
    flags = []
    ch = chp_share(iso, y)
    measured = all(b.startswith(('eurostat', 'oil_shale_eurostat')) for b, f in ((cs, 'Coal'), (gs, 'Gas'), (os_, 'Other fossil')) if g.get(f, 0) / T > 0.05)
    if ch > 0.3 and not measured: flags.append('chp_not_allocated')   # measured rates already split heat-and-power plants
    if geo / T > 0.05 and geo_src == 'default': flags.append('geothermal_default_rate')
    if geo / T > 0.05 and geo_src not in ('', 'default') and GEO[geo_src]['year'] < 2020: flags.append('geothermal_dated_rate')
    if g.get('Other renewables', 0) / T > 0.05 and not geo_src: flags.append('other_renewables_not_modelled')
    if any(b == 'us_default' and g.get(f, 0) / T > 0.05 for b, f in ((cs, 'Coal'), (gs, 'Gas'), (os_, 'Other fossil'))): flags.append('us_fleet_default_used')
    up = (sum(g.get(f, 0) * r * WTT_RATIO[k] for f, r, k in (('Coal', cr, 'coal'), ('Gas', gr, 'gas'), ('Other fossil', orr, 'oil'))) + g.get('Bioenergy', 0) * BIO_WTT) / T
    # Ranges from both checks (v1.3.0): 80th-percentile gap of all 35 unflagged comparisons (12 government, 23 EEA)
    # 16.5% -> 17; any other flag 20; CHP not allocated (modelled rates only) or default geothermal 30 (v1.2.0: 28.5%)
    unc = 30 if ('geothermal_default_rate' in flags or 'chp_not_allocated' in flags) else 20 if flags else 17
    lc = life.get((iso, y))
    o = off.get(iso)
    L, Ly = loss_for(iso, y)   # World Bank: % of the country's own generation ("share of the total output")
    # Losses = L x generation. A net importer's grid also carries the imports, so the share of the electricity supplied
    # is L x generation / (generation + net imports); for exporters and non-traders it stays L. Per kWh consumed:
    # Ls / (100 - Ls). Generation and imports are taken from the loss rate's own year (v1.4.1).
    Ls = None
    if L is not None:
        gl = gen_e.get((iso, Ly)) or g
        G_, D_ = gl.get('Total generation') or T, gl.get('Demand') or 0
        Ls = L * G_ / max(G_, D_)
    rows.append(dict(iso3=iso, country=iso_name[iso], year=y,
        operational_kg_co2e_per_kwh=dec(e / 1000), operational_kg_co2_per_kwh=dec(eco2 / 1000),
        uncertainty_pct=unc, upstream_kg_co2e_per_kwh=dec(up / 1000),
        lifecycle_ember_kg_co2e_per_kwh=dec(lc / 1000) if lc is not None else '',
        td_loss_rate_pct_latest_wb=dec(loss_latest(iso)[0], 2) if iso in loss else '', fossil_share_pct=round(fossil * 100, 1), coal_share_pct=round(g.get('Coal', 0) / T * 100, 1), gas_share_pct=round(g.get('Gas', 0) / T * 100, 1),
        oil_share_pct=round(g.get('Other fossil', 0) / T * 100, 1), bio_share_pct=round(g.get('Bioenergy', 0) / T * 100, 1),
        geothermal_share_pct=round(geo / T * 100, 1), geothermal_rate_g=round(geo_g, 1) if geo_src else '', geothermal_rate_basis=geo_src,
        coal_rate_g=round(cr), gas_rate_g=round(gr), oil_rate_g=round(orr), rate_basis=f'coal:{cs} gas:{gs} oil:{os_}',
        chp_capacity_share_pct=round(ch * 100), flags=';'.join(flags),
        official_kg_per_kwh=o['value'] if o and o['year'] == y else '', official_gas=o['gas'] if o and o['year'] == y else '',
        official_source=o['source'] if o and o['year'] == y else '',
        boundary='operational (combustion at the generator, plus reservoir gas from geothermal plants); generation basis; T&D losses and imports excluded; AR5 GWP100 (AR6 in operational_kg_co2e_ar6_per_kwh)',
        method='GreenCalculus operational grid factors v' + VER,
        licence='CC BY 4.0' if not (o and o['year'] == y) or OL[o['source']]['reuse'] == 'open' else 'CC BY 4.0, except official_kg_per_kwh (see official_reuse)',
        operational_g_ch4_per_kwh=dec(ch4_f + ch4_b), operational_g_n2o_per_kwh=dec(n2o),
        operational_kg_co2e_ar6_per_kwh=dec(e6 / 1000),
        net_imports_pct_of_demand=round(g['Net imports'] / g['Demand'] * 100, 1) if g.get('Demand') and 'Net imports' in g else '',
        estimate_sources=estimate_sources(cs, gs, os_, geo_src, up, iso in loss),
        official_terms=OL[o['source']]['terms'] if o and o['year'] == y else '',
        official_reuse=OL[o['source']]['reuse'] if o and o['year'] == y else '',
        td_loss_rate_latest_year_wb=loss_latest(iso)[1] or '',
        td_loss_rate_pct_wb=dec(L, 2) if L is not None else '', td_loss_rate_year_wb=Ly or '',
        td_loss_pct_of_supply=dec(Ls, 2) if Ls is not None else '',
        td_loss_kg_co2e_per_kwh_consumed=dec(e / 1000 * Ls / (100 - Ls)) if Ls is not None else ''))
    NEW143 = dict(measured_rate_years=' '.join(f'{f}:{ry[f]}' for f in ('coal', 'gas', 'oil') if f in ry))
    r_ = rows[-1]; ni = r_['net_imports_pct_of_demand']
    NEW143['warnings'] = import_warnings(r_['operational_kg_co2e_per_kwh'], ni)
    # README, Imports and exports: 'In all of these rows Ember publishes a demand figure equal to generation and no net import line'
    assert ni != '' or g.get('Demand') == T, (iso, y, 'no net import figure, and demand is not equal to generation: reword the README')
    # v1.4.2: the electricity lost on the grid also had fuel extracted, processed and transported for it. GHG Protocol
    # Scope 3 Technical Guidance, formula 3.3, values losses at the life-cycle factor (generation + upstream fuel chain),
    # so the upstream part gets its own column and the total is the sum of the two published parts, digit for digit.
    r_ = rows[-1]
    r_['td_loss_upstream_kg_co2e_per_kwh_consumed'] = dec(up / 1000 * Ls / (100 - Ls)) if Ls is not None else ''
    r_['td_loss_total_kg_co2e_per_kwh_consumed'] = (dec(float(r_['td_loss_kg_co2e_per_kwh_consumed']) + float(r_['td_loss_upstream_kg_co2e_per_kwh_consumed']))
                                                    if Ls is not None else '')
    r_.update(NEW143)   # v1.4.3 columns go last, so the 43 earlier columns keep their order
fn = os.path.join(OUTD, f'grid-operational-estimates-{VER}.csv')
with open(fn, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
latest = {}
for r in rows: latest[r['iso3']] = r
print('bio heat rate', round(BIO_HR, 2), 'bio WTT g/kWh', round(BIO_WTT, 1)); print('rows', len(rows), 'countries', len(latest), 'years', min(r['year'] for r in rows), '-', max(r['year'] for r in rows))
print('latest-year flags:', {k: sum(1 for r in latest.values() if k in r['flags']) for k in ('chp_not_allocated', 'geothermal_default_rate', 'geothermal_dated_rate', 'other_renewables_not_modelled', 'us_fleet_default_used')})
print('wrote', fn)
