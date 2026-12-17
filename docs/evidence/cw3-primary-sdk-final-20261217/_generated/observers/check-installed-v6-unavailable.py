import hashlib,json,sys,zipfile
from pathlib import Path
import open_building_analytics.condenser_water as api
base=Path(__file__).parent
source=base/'source'
module=Path(api.__file__).resolve().parent
assert 'site-packages' in str(module)
expected={p.relative_to(source/'packages/python/src').as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (source/'packages/python/src').rglob('*.py')}
wheel=next((base/'unavailable-python-v6-dist').glob('*.whl'))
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
class Poison:
    def __str__(self):raise AssertionError('payload coerced')
    def __iter__(self):raise AssertionError('payload iterated')
records=[]
for selector in [*api.RULES,'unknown',None,Poison()]:
    try:api.evaluate_exact(selector,Poison())
    except api.CondenserWaterError as e:
        assert (e.code,e.path)==('profile_unavailable','')
        records.append(e.wire(selector))
    else:raise AssertionError('unavailable accepted')
(base/'python-v6-unavailable-first.json').write_text(json.dumps(dict(module=str(module),python=sys.version,importableModules=len(expected),authorityMembers=len(index['files']),controls=records),indent=2)+'\n')
print('PASS',len(expected),'importable modules;',len(index['files']),'authority members;',len(records),'default poisoned preaccess controls')
