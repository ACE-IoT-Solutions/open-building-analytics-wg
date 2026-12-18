"""Saved source/Git/JSON review only; no candidate imports, subprocess producers or SQL."""
from pathlib import Path
import ast
import copy
import gzip
import hashlib
import json
import subprocess

ROOT = Path('/tmp/oba-apar-r-native-20261216')
OUT = Path(__file__).parent
BASE = ROOT / 'docs/evidence/vpacc-sql-production-source-20261217/_generated'
SHA = lambda b: hashlib.sha256(b).hexdigest()
def blob(ref, path):
    return subprocess.check_output(['git', '-C', str(ROOT), 'show', ref + ':' + path])
def canonical(d):
    return SHA(json.dumps(d, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode())
def member(raw, wanted):
    # Locate a decoded object member without reserializing any surrounding bytes.
    text = raw.decode('utf-8')
    dec = json.JSONDecoder()
    i = text.index('{') + 1
    while True:
        while text[i].isspace() or text[i] == ',': i += 1
        assert text[i] != '}'
        key, i = dec.raw_decode(text, i)
        while text[i].isspace(): i += 1
        assert text[i] == ':'
        i += 1
        while text[i].isspace(): i += 1
        start = i
        value, i = dec.raw_decode(text, i)
        if key == wanted:
            return len(text[:start].encode()), len(text[:i].encode()), value

receipt = json.loads((BASE/'overlay/receipt.json').read_bytes())
assert len(receipt['files']) == 49
assert len({r['path'] for r in receipt['files']}) == 49
pins = {}
python_files = 0
for row in receipt['files']:
    path = row['path']
    assert not Path(path).is_absolute() and '..' not in Path(path).parts
    after = (BASE/'overlay/postimages'/path).read_bytes()
    assert len(after) == row['after']['bytes'] and SHA(after) == row['after']['sha256']
    assert after == blob(receipt['source'], path) == (ROOT/path).read_bytes()
    if row['before']:
        before = blob(receipt['target'], path)
        assert len(before) == row['before']['bytes'] and SHA(before) == row['before']['sha256']
    else:
        result = subprocess.run(['git','-C',str(ROOT),'cat-file','-e',receipt['target']+':'+path],capture_output=True)
        assert result.returncode != 0
    if path.endswith('.py'):
        ast.parse(after, filename=path)
        python_files += 1
    pins[path] = SHA(after)
assert SHA((BASE/'overlay/source-only.patch').read_bytes()) == receipt['patchSha256']
qualified = json.loads((BASE/'qualified-native-before.json').read_bytes())
assert len(qualified['files']) == 28
projection = json.loads((BASE/'source-projection.json').read_bytes())
assert len(projection['unchangedNativeFiles']) == 26
for row in projection['unchangedNativeFiles']:
    b = (ROOT/row['path']).read_bytes()
    assert len(b) == row['bytes'] and SHA(b) == row['sha256']
    assert b == blob(qualified['nativeSource'],row['path'])
for name in ('duckdb.sql','postgres-parts.sql','postgres-underflow.sql','postgres-overflow.sql','postgres-operations.sql','README.md'):
    path = 'packages/sql/unitary_fcu/primitives/'+name
    assert (ROOT/path).read_bytes() == blob('8dd295d5',path)

cards = json.loads((BASE/'cards-proposal.json').read_bytes())
assert len(cards['cards']) == 3
for row in cards['cards']:
    path = row['path']
    old = (BASE/'card-before'/path).read_bytes()
    new = (BASE/'card-proposed'/path).read_bytes()
    assert SHA(old) == row['before'] and SHA(new) == row['proposed']
    assert old == blob(receipt['target'],path) == (ROOT/path).read_bytes()
    a,b,_ = member(old,'implementations')
    c,d,oldsql = member(old[a:b],'sql')
    e,f,_ = member(new,'implementations')
    g,h,newsql = member(new[e:f],'sql')
    assert old[:a+c] == new[:e+g] and old[a+d:] == new[e+h:]
    assert newsql == dict(oldsql,status='implemented',path=row['queryPath'],notes=cards['notes'])
    x,y = json.loads(old),json.loads(new)
    y['implementations']['sql'] = x['implementations']['sql']
    assert x == y

schema_meta = json.loads((BASE/'schema/receipt.json').read_bytes())
before_raw = gzip.decompress((BASE/'schema/before.json.gz').read_bytes())
after_raw = gzip.decompress((BASE/'schema/proposed.json.gz').read_bytes())
assert SHA(before_raw) == schema_meta['beforeRaw'] and SHA(after_raw) == schema_meta['afterRaw']
assert before_raw == blob(receipt['target'],'spec/rule-card.schema.json')
before,after = json.loads(before_raw),json.loads(after_raw)
assert canonical(before) == schema_meta['before'] and canonical(after) == schema_meta['after']
def target(d):
    return d['allOf'][0]['else']['else']['else']['else']['allOf'][1]['then']['allOf'][2]['then']['properties']['implementations']['properties']
restored = copy.deepcopy(after)
assert len(after['allOf']) == len(before['allOf'])+1
target(restored)['sql'] = target(before)['sql']
restored['allOf'].pop()
assert restored == before
sql = target(after)['sql']['oneOf']
assert sql[0] == {'properties':{'status':{'const':'not_implemented'},'path':{'type':'null'}},'required':['status','path']}
assert sql[1]['properties']['path']['enum'] == [r['queryPath'] for r in cards['cards']]
assert sql[1]['properties']['notes'] == {'const':cards['notes']}
reverse = after['allOf'][-1]
assert set(reverse['then']['properties']['id']['enum']) == {r['id'] for r in cards['cards']}
for clause,name in zip(reverse['then']['allOf'],('airflow','zone-temperature','reheat-differential')):
    assert clause['if']['properties']['id'] == {'const':'vpacc.'+name}
    assert clause['then']['properties']['implementations']['properties']['sql']['properties']['path'] == {'const':'packages/sql/vpacc/rules/'+name+'.sql'}

raw = (ROOT/'docs/evidence/vpacc-sql-native-20261217/_generated/authority-before.json').read_bytes()
assert SHA(raw) == 'fe55d154a333cc38b9939e29203164180eaa11c35024e04413772c233ee122b1'
authority = {r['path']:r for r in json.loads(raw)['files']}
ledger_path = 'docs/evidence/vpacc-rich-hand-contracts/_generated/case-ledger.json'
raw = (ROOT/ledger_path).read_bytes()
assert SHA(raw) == authority[ledger_path]['sha256']
ledger = json.loads(raw)
assert len(ledger) == len({r['sourceCase'] for r in ledger}) == 73
expected_cases = {p.relative_to(ROOT).as_posix() for n in ('airflow','zone-temperature','reheat-differential') for p in (ROOT/'rules/vpacc'/n/'vectors').glob('*/case.json')}
assert {r['sourceCase'] for r in ledger} == expected_cases
owned = set()
typed = []
for row in ledger:
    case = json.loads((ROOT/row['sourceCase']).read_bytes())
    paths = [row['sourceCase'],row['sourceInput'],row['richExpected']]
    if 'typedInput' in case:
        assert case['typedInput']['format'] == 'vpacc-typed-rows-v1'
        paths.append((Path(row['sourceCase']).parent/case['typedInput']['path']).as_posix())
        typed.append(row['sourceCase'])
    for path in paths:
        raw = (ROOT/path).read_bytes()
        assert len(raw) == authority[path]['bytes'] and SHA(raw) == authority[path]['sha256']
        owned.add(path)
    assert SHA((ROOT/row['richExpected']).read_bytes()) == row['richExpectedSha256']
assert len(typed) == 1
out = dict(scope='Independent source/Git/JSON/AST only; zero candidate imports, producer, native, backend, oracle, build or test calls',verdict='SOURCE_CLEAR',target=receipt['target'],source=receipt['source'],overlayFiles=49,pythonASTs=python_files,native26ExactQualified=True,primitive6Exact8dd=True,lexicalSQLOnlyCards=3,schemaForeignProjectionExact=True,sourceCases=73,ownedOriginalPaths=len(owned),typedOriginalViaPublicJSON=typed,pins=pins,limits=['No new artifact/install/CLI/native qualification','No independent rerun of scientific source or historical SQL bodies','CW179 schema recut/current card/schema application and fresh installed normal73 remain required'])
(OUT/'receipt.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='pins'},indent=2))
