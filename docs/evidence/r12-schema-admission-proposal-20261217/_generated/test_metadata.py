"""Metadata-only local-schema and exact-custody checks; no project evaluator imports."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import tempfile
import jsonschema
import referencing

O=Path(__file__).parent
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
before=json.loads((O/'rule-card-before.json').read_bytes());after=json.loads((O/'rule-card-proposed.json').read_bytes())
spec=importlib.util.spec_from_file_location('r12_meta',O/'r12_schema_admission.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
def forbidden(uri):raise AssertionError('No remote schema retrieval: '+uri)
resources=[]
for file in (R/'spec').rglob('*.json'):
 d=json.loads(file.read_bytes())
 if isinstance(d,dict)and '$id'in d and '$schema'in d:
  resource=referencing.Resource.from_contents(d);resources.extend([(d['$id'],resource),(file.name,resource)])
registry=referencing.Registry(retrieve=forbidden).with_resources(resources)
v=jsonschema.Draft202012Validator(after,registry=registry)
base=jsonschema.Draft202012Validator(before,registry=registry)
counts={}
def check(name,ok):
 assert ok,name
 counts[name.split(':')[0]]=counts.get(name.split(':')[0],0)+1
cards={json.loads(p.read_bytes())['id']:json.loads(p.read_bytes())for p in(R/'rules').rglob('card.yaml')}
for id,c in cards.items():check('current121:'+id,v.is_valid(c))
props=Path('/tmp/oba-r12-admission-proposal-20261217/proposed/rules/openfdd')
for id,path in module.R12_PATHS.items():
 c=json.loads((props/id.split('.')[1]/'card.yaml').read_bytes())
 check('before-rejects-promoted:'+id,not base.is_valid(c));check('after-accepts-promoted:'+id,v.is_valid(c))
 for status in ['not_implemented','verified']:
  x=deepcopy(c);x['implementations']['r']['status']=status;check('bad-status:'+id+status,not v.is_valid(x))
 for val in [None,'packages/r/R/economizer-api.R','packages/r/R/api.R']:
  x=deepcopy(c);x['implementations']['r']['path']=val;check('bad-path:'+id+str(val),not v.is_valid(x))
 x=deepcopy(c);x['implementations']['r']['expressible']=False;check('active-not-expressible:'+id,not v.is_valid(x))
 for other,foreignpath in module.R12_PATHS.items():
  if other==id:continue
  x=deepcopy(c);x['implementations']['r']['path']=foreignpath;check('cross-rule-path:'+id+other,not v.is_valid(x))
for path in module.R12_PATHS.values():
 x=deepcopy(cards['g36.mzvav.fc01']);x['implementations']['r'].update(status='implemented',path=path);check('foreign-family-path:'+path,not v.is_valid(x))
peeled=deepcopy(after);peeled['allOf'].pop()
for i in [2,3,5]:peeled['allOf'][i]['then']['properties']['implementations']['properties']['r']=deepcopy(before['allOf'][i]['then']['properties']['implementations']['properties']['r'])
check('whole-foreign-projection',peeled==before)
with tempfile.TemporaryDirectory(prefix='oba-r12-meta-')as td:
 root=Path(td);w=root/module.EVIDENCE/'rule-card-before.json';w.parent.mkdir(parents=True);w.write_bytes((O/'rule-card-before.json').read_bytes())
 check('exact-inverse',module.before_r12_schema(after,root)==before)
 for i in range(len(after['allOf'])):
  x=deepcopy(after);x['allOf'][i]['description']='unknown mutation';check('unknown-allOf-no-inverse:'+str(i),module.before_r12_schema(x,root)==x)
 x=deepcopy(after);x['description']='unknown';check('unknown-root-no-inverse',module.before_r12_schema(x,root)==x)
 w.write_bytes(b'{}');
 try:module.before_r12_schema(after,root)
 except ValueError:check('bad-witness-fails',True)
 else:raise AssertionError('bad witness accepted')
result={'scope':'SOURCE/metadata only; no native science/build/backend/canonical writes','checks':counts,'totalAssertions':sum(counts.values()),'firstMismatch':None}
(O/'test-receipt.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
