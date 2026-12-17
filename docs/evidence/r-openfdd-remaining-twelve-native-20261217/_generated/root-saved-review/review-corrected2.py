from pathlib import Path
import sys,json,struct
import jsonschema
ROOT=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
BASE=Path('/tmp/oba-r12-qualification-20261217')
sys.path.insert(0,str(ROOT))
from conformance.schedule_runtime import decode_case as schedule_case
from conformance.reset_trim import decode_case as reset_case,request_json
loads=lambda b:json.loads(b,parse_int=float,parse_float=float)
checks={'bodies':0,'numbers':0,'sourceRequests':0,'declaredErrors':0}
def same(a,b):
 assert type(a) is type(b),(type(a),type(b))
 if type(b) is float:
  assert struct.pack('>d',a)==struct.pack('>d',b),(a,b)
  checks['numbers']+=1
 elif type(b) is dict:
  assert a.keys()==b.keys(),(set(a),set(b))
  for k in b:same(a[k],b[k])
 elif type(b) is list:
  assert len(a)==len(b)
  for x,y in zip(a,b):same(x,y)
 else:assert a==b,(a,b)
expected={};requests={}
for slug in ('sched-1','sched-247','sched-motor-offhrs','short-cycle'):
 for path in sorted((ROOT/'rules/openfdd'/slug/'vectors').glob('*/request.json')):
  c=schedule_case(path,'openfdd.'+slug,root=ROOT);key=('openfdd.'+slug,c['id']);expected[key]=loads(json.dumps(c['expected']));requests[key]=c['request'].encode().hex()
for slug in ('reset-1','trim-1'):
 for path in sorted((ROOT/'rules/openfdd'/slug/'vectors').glob('*/case.json')):
  c=reset_case(path,'openfdd.'+slug,root=ROOT);key=('openfdd.'+slug,c['case_id']);expected[key]=loads(json.dumps(c['expected']));requests[key]=request_json(path,'openfdd.'+slug,root=ROOT).encode().hex()
assert len(expected)==595
for slug in ('econ-1','econ-2','econ-3','econ-4','econ-5','econ-6','ahu-ducthi','ahu-satdev','ahu-simul','cmd-1','dmp-1','vlv-1'):
 for path in sorted((ROOT/'rules/openfdd'/slug/'vectors').glob('*/expected.json')):expected[('openfdd.'+slug,path.parent.name)]=loads(path.read_bytes())
assert len(expected)==1109
canonical=json.loads((ROOT/'conformance/results/python.json').read_bytes())
keys={(r['ruleId'],r['caseId']) for r in canonical['results']};assert len(keys)==3405
schema=json.loads((ROOT/'conformance/results.schema.json').read_bytes());digests=[]
for runtime in ('current','previous'):
 report=json.loads((BASE/(runtime+'-normal97-first.json')).read_bytes());jsonschema.validate(report,schema)
 rows=report['results'];assert len(rows)==3405 and {(r['ruleId'],r['caseId']) for r in rows}==keys
 assert all(r['pass'] and not r['differences'] and r['level']==2 for r in rows)
 digests.append(report['corpusDigest'])
 actual=json.loads((BASE/(runtime+'-normal97-actuals-first.json')).read_bytes());assert len(actual)==1109 and {(r['ruleId'],r['caseId']) for r in actual}==expected.keys()
 for r in actual:
  key=(r['ruleId'],r['caseId']);body=loads(r['rawJson']);e=expected[key]
  if key[0].startswith('openfdd.econ-') and 'error' in e:
   assert set(body)=={'error'}
   assert set(body['error'])=={'code','path','message','sqlstate'} and all(type(v) is str for v in body['error'].values())
   if 'profileId' in e:assert e['profileId']=='openfdd-economizer-postgres-16b34032-v1'
   same({k:body['error'][k] for k in e['error']},e['error']);checks['declaredErrors']+=1
  else:same(body,e)
  if key in requests:assert r['originalRequestUtf8Hex']==requests[key];checks['sourceRequests']+=1
  checks['bodies']+=1
assert len(set(digests))==1
result={'passed':True,'normalReportsPerRuntime':{'rules':97,'cases':3405,'allLevel2Pass':True,'closedMembershipMatchesCurrentPythonCorpus':True},'fullSourceBodiesPerRuntime':1109,'newTwelveBodiesPerRuntime':950,'earlierScreeningBodiesPerRuntime':159,'checks':checks,'rPrivateCorpusDigest':digests[0],'scope':'Independent saved-only source-family body checks; source expectations extracted with existing pinned data-only decoders, no candidate imports/calls or original oracle execution. All3405 normal rows schema/membership/pass reviewed; raw older2296 bodies are not independently captured here. Private97 metadata only; does not promote currentRoot85.','candidateCalls':False}
(Path(__file__).parent/'receipt.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
