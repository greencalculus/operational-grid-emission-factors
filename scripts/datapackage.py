"""Write or check datapackage.json against the files in data/ (v1.4.1).

    python3 scripts/datapackage.py          # sets version, paths, byte counts and SHA-256 from the files on disk
    python3 scripts/datapackage.py --check  # changes nothing; exits 1 if anything declared differs from the files

1.4.0 shipped with the byte counts and checksums of 1.3.0 because they were edited by hand.
Both are now computed here, and --check runs on every push (.github/workflows/check.yml).
It also refuses a CSV whose columns differ from the schema, or a column with no description."""
import csv, hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DP = os.path.join(ROOT, 'datapackage.json')
VER = re.search(r"^VER = '([\d.]+)'", open(os.path.join(ROOT, 'scripts', 'build_dataset.py')).read(), re.M).group(1)
STEMS = ('grid-operational-estimates', 'validation', 'validation-eea')  # resource name = <stem>-<version>

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def expected(dp):
    """The datapackage as it must be for the files now in data/."""
    dp = json.loads(json.dumps(dp)); dp['version'] = VER
    problems = []
    for res in dp['resources']:
        stem = next(s for s in sorted(STEMS, key=len, reverse=True) if res['name'].startswith(s + '-'))
        res['name'] = f'{stem}-{VER}'; res['path'] = f'data/{stem}-{VER}.csv'
        p = os.path.join(ROOT, res['path'])
        if not os.path.exists(p): problems.append(f'missing file {res["path"]}'); continue
        res['bytes'] = os.path.getsize(p); res['hash'] = 'sha256:' + sha256(p)
        with open(p, newline='', encoding='utf-8') as f: header = next(csv.reader(f))
        fields = [x['name'] for x in res['schema']['fields']]
        if header != fields:
            problems.append(f'{res["path"]}: columns differ from schema; not in schema {[c for c in header if c not in fields]}, '
                            f'not in file {[c for c in fields if c not in header]}' + ('' if set(header) != set(fields) else ', or order differs'))
        problems += [f'{res["path"]}: no description for {x["name"]}' for x in res['schema']['fields'] if not x.get('description', '').strip()]
    return dp, problems

def main():
    cur = json.load(open(DP, encoding='utf-8'))
    want, problems = expected(cur)
    if '--check' in sys.argv:
        for a, b in zip(cur['resources'], want['resources']):
            for k in ('name', 'path', 'bytes', 'hash'):
                if a.get(k) != b.get(k): problems.append(f'{b["path"]}: {k} declared {a.get(k)!r}, file gives {b.get(k)!r}')
        if cur.get('version') != VER: problems.append(f'version declared {cur.get("version")!r}, build_dataset.py says {VER!r}')
        if problems: print('datapackage.json does NOT match the files:\n  ' + '\n  '.join(problems)); sys.exit(1)
        print(f'datapackage.json matches all {len(want["resources"])} files (version {VER})'); return
    if problems: print('refusing to write:\n  ' + '\n  '.join(problems)); sys.exit(1)
    tmp = DP + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f: json.dump(want, f, indent=2, ensure_ascii=False); f.write('\n')
    os.replace(tmp, DP)
    for r in want['resources']: print(f'{r["path"]}  {r["bytes"]:,} bytes  {r["hash"]}')

main()
