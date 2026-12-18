import hashlib,json,sys
from pathlib import Path
root=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216').resolve()
base=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import open_building_analytics.condenser_water as api
from conformance.condenser_water import run
from conformance.condenser_water_protocol import RULES
module=Path(api.__file__).resolve().parent
assert 'site-packages' in str(module) and not module.is_relative_to(root)
sha=lambda body:hashlib.sha256(body).hexdigest()
contract_raw=(module/'source/_generated/contract.json').read_bytes()
assert sha(contract_raw)=='8707d1b332c9666d8ace4e56dcac0db3ff8a3f63693e586c99473585ba78b57d'
contract=json.loads(contract_raw);index=json.loads((module/'source/_generated/authority-index.json').read_bytes())
bundle=module/'bundle'
for row in index['files']:
 assert sha((bundle/row['path']).read_bytes())==row['sha256']
for name in contract['mutableQualificationFiles']:
 assert (bundle/name).read_bytes()==(root/name).read_bytes()
report,captures=run(root,'python')
(base/'cw-v3-python-report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
(base/'cw-v3-python-captures.json').write_text(json.dumps(captures,indent=2,allow_nan=False)+'\n')
assert len(report['results'])==21 and all(r['pass'] for r in report['results'])
class Poison:
 def __str__(self):raise AssertionError('payload conversion')
 def __bytes__(self):raise AssertionError('payload bytes')
 def __iter__(self):raise AssertionError('payload iteration')
controls=[]
for selector in RULES:
 api.preflight(selector);controls.append({'scope':'qualified preflight','selector':selector,'pass':True})
def refuse(selector,code,scope):
 try:api.evaluate_exact(selector,Poison());raise AssertionError('poison request accepted')
 except api.CondenserWaterError as error:
  value=error.wire(selector);assert value['error']['code']==code
  controls.append({'scope':scope,'selector':selector,'response':value})
for selector in ['unknown',None]:refuse(selector,'rule_identity','selector before payload')
card=bundle/contract['qualifiedCards'][0]['path'];original=card.read_bytes()
try:
 card.write_bytes(original+b'\n')
 for selector in [*RULES,'unknown']:refuse(selector,'profile_unavailable','actual stale own-card before selector/payload')
finally:card.write_bytes(original)
assert card.read_bytes()==original
# Actual historical five-file NIM physical variant, separately labeled; not a new release artifact.
files=contract['mutableQualificationFiles'];saved={name:(bundle/name).read_bytes() for name in files}
preimages={name:(root/'docs/evidence/cw3-qualified-postimages-20261217/_generated/before'/name).read_bytes() for name in files}
try:
 for name,body in preimages.items():(bundle/name).write_bytes(body)
 for selector in [*RULES,'unknown']:refuse(selector,'profile_unavailable','physical historical default-NIM variant before payload')
finally:
 for name,body in saved.items():(bundle/name).write_bytes(body)
assert all((bundle/name).read_bytes()==body for name,body in saved.items())
(base/'cw-v3-python-guards.json').write_text(json.dumps({'controls':controls,'count':len(controls),'actualInstalledBundleRestored':True,'defaultVariantScope':'five historical physical metadata files only; no release artifact claim','nimPreimages':{name:sha(body) for name,body in preimages.items()}},indent=2)+'\n')
print('PASS installed CW-v3 full21, complete179/currentqualified5, thirteen preflight/poison/physical controls')
