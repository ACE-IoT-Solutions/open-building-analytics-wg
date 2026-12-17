import hashlib,json,sys,zipfile
from pathlib import Path
import open_building_analytics.condenser_water as api
base=Path(__file__).parent
source=base/'positive-source'
module=Path(api.__file__).resolve().parent
assert 'site-packages' in str(module)
expected={p.relative_to(source/'packages/python/src').as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (source/'packages/python/src').rglob('*.py')}
wheel=next((base/'positive-python-v6-dist').glob('*.whl'))
with zipfile.ZipFile(wheel) as z:
    actual={p:hashlib.sha256(z.read(p)).hexdigest() for p in z.namelist() if p.endswith('.py') and '/bundle/' not in p and p.startswith(('open_building_analytics/','open_building_analytics_wg/'))}
assert actual==expected,dict(missing=sorted(expected.keys()-actual.keys()),extra=sorted(actual.keys()-expected.keys()),changed=[p for p in actual.keys()&expected.keys() if actual[p]!=expected[p]])
contract=json.loads((module/'source/_generated/contract.json').read_bytes())
index=json.loads((module/'source/_generated/authority-index.json').read_bytes())
for r in index['files']:
    raw=(module/'bundle'/r['path']).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==r['sha256'],r['path']
for p in contract['mutableQualificationFiles']:
    assert (module/'bundle'/p).read_bytes()==(source/p).read_bytes(),p
(base/'python-v6-positive-source-custody.json').write_text(json.dumps(dict(module=str(module),importableModules=len(expected),authorityMembers=len(index['files']),mutableFiles=len(contract['mutableQualificationFiles'])),indent=2)+'\n')
print('PASS positive source/installed closure')
