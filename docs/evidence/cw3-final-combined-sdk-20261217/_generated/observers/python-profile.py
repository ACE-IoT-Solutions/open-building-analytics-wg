import hashlib,json,struct,sys,zipfile
from pathlib import Path
b=Path(__file__).parent;s=b/'source';sys.path.insert(0,str(s))
import open_building_analytics.condenser_water as api
from conformance.condenser_water import run
from conformance.condenser_water_protocol import PROFILE,RULES
module=Path(api.__file__).resolve().parent;assert 'site-packages' in str(module),module
source=s/'packages/python/src';expected={p.relative_to(source).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in source.rglob('*.py')}
wheel=next((b/'python-sdk').glob('*.whl'))
with zipfile.ZipFile(wheel) as z:
 actual={p:hashlib.sha256(z.read(p)).hexdigest() for p in z.namelist() if p.endswith('.py') and '/bundle/' not in p and p.startswith(('open_building_analytics/','open_building_analytics_wg/'))}
assert actual==expected,{'missing':list(expected.keys()-actual.keys()),'extra':list(actual.keys()-expected.keys()),'changed':[k for k in actual.keys()&expected.keys() if actual[k]!=expected[k]]}
contract=json.loads((module/'source/_generated/contract.json').read_bytes());index=json.loads((module/'source/_generated/authority-index.json').read_bytes())
for row in index['files']:assert hashlib.sha256((module/'bundle'/row['path']).read_bytes()).hexdigest()==row['sha256'],row['path']
for name in contract['mutableQualificationFiles']:assert (module/'bundle'/name).read_bytes()==(s/name).read_bytes(),name
(b/'python-installed-custody.json').write_text(json.dumps({'module':str(module),'importables':len(expected),'authority':len(index['files']),'physical':len(contract['mutableQualificationFiles']),'contractSha256':hashlib.sha256((module/'source/_generated/contract.json').read_bytes()).hexdigest()},indent=2)+'\n')
# The normal producer is also the ONE complete installed public-API21 campaign.
report,captures=run(s,'python');(b/'cw-primary-python-report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n');(b/'cw-primary-python-captures.json').write_text(json.dumps(captures,indent=2,allow_nan=False)+'\n');assert len(report['results'])==21 and all(r['pass'] for r in report['results']),report
class Poison:
 def __str__(self):raise AssertionError('payload conversion')
 def __bytes__(self):raise AssertionError('payload bytes')
 def __iter__(self):raise AssertionError('payload iteration')
rows=[]
for selector in ['unknown',None]:
 try:api.evaluate_exact(selector,Poison());raise AssertionError('selector accepted')
 except api.CondenserWaterError as e:
  actual=e.wire(selector);assert actual['error']['code']=='rule_identity',actual;rows.append({'scope':'qualified selector-before-payload','selector':selector,'actual':actual})
# Actual installed own-bundle physical refusal, followed by byte-exact restore.
card=module/'bundle'/contract['qualifiedCards'][0]['path'];before=card.read_bytes();card.write_bytes(before+b'\n')
try:
 for selector in [*RULES,'unknown']:
  try:api.evaluate_exact(selector,Poison());raise AssertionError('stale physical card accepted')
  except api.CondenserWaterError as e:
   actual=e.wire(selector);assert actual['error']['code']=='profile_unavailable',actual;rows.append({'scope':'actual installed stale own-card before selector/payload','selector':selector,'actual':actual})
finally:card.write_bytes(before)
assert card.read_bytes()==before
(b/'python-current-guards.json').write_text(json.dumps(rows,indent=2)+'\n');print('PASS installed complete21/normalreport/custody/6guards')
