from pathlib import Path
from copy import deepcopy
import hashlib,json,runpy,subprocess,sys
root=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');out=Path(__file__).parent
sys.path.insert(0,str(root));sys.dont_write_bytecode=True
sha=lambda b:hashlib.sha256(b).hexdigest()
canon=lambda v:sha(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode())
paths=['scripts/vpacc_r_custody.py','scripts/minimum_oa/custody.py','scripts/schedule_runtime_metadata.py','scripts/vpacc_profiles.py','conformance/tests/reset_trim_admission_support.py','conformance/tests/schedule_runtime_admission_support.py','conformance/tests/vpacc_admission_support.py','conformance/tests/test_vpacc_r_custody.py','conformance/tests/test_minimum_oa_metadata.py','conformance/tests/test_source_catalog_admission.py','spec/rule-card.schema.json']
inputs={p:sha((root/p).read_bytes()) for p in paths};h=runpy.run_path(str(root/paths[0]));pre=root/h['PREIMAGES'];indexbody=(pre/'index.json').read_bytes();assert sha(indexbody)==h['INDEX_SHA'];index=json.loads(indexbody);assert index['sourceCommit'].startswith('c0f38430') and set(index['cards'])==h['CARDS']
sbox=out/'owned-copies';sbox.mkdir(exist_ok=True)
for p in [pre/'index.json',*(pre/r for r in sorted(h['CARDS']))]:
 t=sbox/p.relative_to(root);t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(p.read_bytes())
records=[]
for r in sorted(h['CARDS']):
 prior=subprocess.check_output(['git','show','c0f38430:'+r],cwd=root);current=(root/r).read_bytes();pins=index['cards'][r];assert prior==(pre/r).read_bytes() and sha(prior)==pins['before'] and sha(current)==pins['after']
 old,new=json.loads(prior),json.loads(current);oldr=deepcopy(old['implementations']['r']);newr=deepcopy(new['implementations']['r']);wanted=deepcopy(oldr);wanted.update(path=h['R_PATH'],status='implemented',notes=h['NOTES']);assert newr==wanted
 old['implementations'].pop('r');new['implementations'].pop('r');assert old==new
 block=lambda v:('    "r": '+json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False).replace('\n','\n    ')).encode()
 assert prior.count(block(oldr))==1 and current==prior.replace(block(oldr),block(wanted),1)
 assert h['promoted_bytes'](prior)==current and h['historical_bytes'](root,root/r)==prior
 target=sbox/r;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(current);assert h['preserves_card'](sbox,r,pins['before'])
 mutations=[]
 for name in ['revision','math','python','sql','rpath','rstatus','rnotes','rreason','rforeign','whitespace']:
  v=json.loads(current)
  if name=='revision':v['revision']+=1
  elif name=='math':v['math']['latex']+=' + 0'
  elif name=='python':v['implementations']['python']['path']='foreign.py'
  elif name=='sql':v['implementations']['sql'].update(status='implemented',path=h['R_PATH'])
  elif name=='rpath':v['implementations']['r']['path']='foreign.R'
  elif name=='rstatus':v['implementations']['r']['status']='verified'
  elif name=='rnotes':v['implementations']['r']['notes']+=' changed'
  elif name=='rreason':v['implementations']['r']['reason']='other'
  elif name=='rforeign':v['implementations']['r']['foreign']=1
  body=b' '+current if name=='whitespace' else (json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode();assert body!=current
  if name=='whitespace':assert json.loads(body)==json.loads(current)
  target.write_bytes(body);assert not h['preserves_card'](sbox,r,pins['before'])
  try:h['historical_bytes'](sbox,target)
  except ValueError:pass
  else:raise AssertionError((r,name))
  mutations.append(name)
 target.write_bytes(current);records.append({'path':r,**pins,'gitC0PreimageExact':True,'onlyRThreeFields':True,'otherRawBytesPreserved':True,'rejected':mutations,'literal5dot0SubnormalOccurrences':current.count(b'5.0e-324')})
old=json.loads(subprocess.check_output(['git','show','c0f38430:spec/rule-card.schema.json'],cwd=root));schema=json.loads((root/'spec/rule-card.schema.json').read_bytes());assert canon(old)==h['SCHEMA_BEFORE'] and canon(schema)==h['SCHEMA_AFTER']
branch=['allOf',0,'else','else','allOf',1,'then','allOf',2,'then','properties','implementations','properties']
def at(v):
 for k in branch:v=v[k]
 return v
v=deepcopy(schema);at(v)['r']=at(old)['r'];assert v==old and h['before_vpacc_r'](schema)==old
from scripts.minimum_oa.custody import before_minimum_oa,SCHEMA_BEFORE as OA
from scripts.firstsix_sql_custody import before_sql,SCHEMA_BEFORE as SQL
from scripts.unitary_profile_custody import before_profiles,SCHEMA_BEFORE as PROFILE
assert canon(before_minimum_oa(schema))==OA and canon(before_sql(schema))==SQL and canon(before_profiles(before_sql(schema)))==PROFILE
for name in ['root-title','python-branch','foreign-math','r-path']:
 v=deepcopy(schema)
 if name=='root-title':v['title']='unknown'
 elif name=='python-branch':at(v)['python']={'properties':{'path':{'const':'foreign'}}}
 elif name=='foreign-math':v['properties']['math']['foreign']=True
 else:at(v)['r']['anyOf'][1]['properties']['path']['const']='foreign'
 assert h['before_vpacc_r'](v)==v and before_minimum_oa(v)==v and before_sql(v)==v
for p in [sbox/h['PREIMAGES']/'index.json',sbox/h['PREIMAGES']/records[0]['path']]:
 b=p.read_bytes();p.write_bytes(b+b' ');assert not h['preserves_card'](sbox,records[0]['path'],records[0]['before']);p.write_bytes(b)
for r in ['rules/vpacc/airflow/card.yaml ','rules/vpacc/unknown/card.yaml','rules/apar/r01/card.yaml']:assert not h['preserves_card'](root,r,records[0]['before'])
assert inputs=={p:sha((root/p).read_bytes()) for p in paths}
receipt={'status':'CLEAR','scope':'Source/hash and isolated metadata-copy probes; no scientific evaluator/build/Root writes','head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'baseline':'c0f38430','inputs':inputs,'indexSha256':sha(indexbody),'cards':records,'schemaAfter':canon(schema),'schemaBefore':canon(old),'onlySchemaRBranch':True,'unknownSchemaMutationsRetained':4,'originalSchemaPins':{'oa':OA,'sql':SQL,'profiles':PROFILE},'zeroInputDrift':True,'nonblockingNote':'All3 cards contain0 literal5.0e-324 tokens, so that count-equality assertion is vacuous. Actual same-value whitespace rejection and whole-byte postimage comparison are meaningful.'}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
