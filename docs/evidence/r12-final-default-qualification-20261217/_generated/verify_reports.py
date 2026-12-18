from pathlib import Path
import json,struct,hashlib,sys
from jsonschema import Draft202012Validator
O=Path(__file__).parent;C=O/'source';sys.path.insert(0,str(C));from conformance.provenance import corpus_digest
v=sys.argv[1];report=O/(v+'-normal97-report.json');d=json.loads(report.read_bytes());Draft202012Validator(json.loads((C/'conformance/results.schema.json').read_bytes())).validate(d)
want=set();ids=set();schedule={'openfdd.sched-1','openfdd.sched-247','openfdd.sched-motor-offhrs','openfdd.short-cycle'}
for f in(C/'rules').rglob('card.yaml'):
 c=json.loads(f.read_bytes());id=c['id']
 if c['implementations']['r']['status']not in('implemented','verified'):continue
 ids.add(id)
 for case in(f.parent/'vectors').glob('*/'+('request.json'if id in schedule else'case.json')):
  a=json.loads(case.read_bytes());key=(id,case.parent.name if id in schedule else a.get('id',a.get('case_id')));assert key not in want;want.add(key)
actual=[(x['ruleId'],x['caseId'])for x in d['results']];assert len(ids)==97 and len(want)==len(actual)==len(set(actual))==3405 and set(actual)==want
assert all(x['pass']is True and x['level']==2 for x in d['results']);digest=corpus_digest(C,'r');assert digest==d['corpusDigest']==json.loads((O/'source-before.json').read_bytes())['corpusDigest']
def eq(a,e):
 if e is None or type(e)in(str,bool):assert type(a)is type(e)and a==e;return
 if type(e)in(int,float):assert type(a)in(int,float)and struct.pack('>d',a)==struct.pack('>d',e);return
 if type(e)is list:
  assert type(a)is list and len(a)==len(e)
  for x,y in zip(a,e):eq(x,y)
 else:
  assert type(a)is dict and a.keys()==e.keys()
  for k in e:eq(a[k],e[k])
raw=json.loads((O/(v+'-normal97-actuals-first.json')).read_bytes());saved={(x['ruleId'],x['caseId']):x for x in raw};assert len(raw)==len(saved)==1109
original=json.loads((O/'original950-inputs-before.json').read_bytes())['records'];assert len(original)==950
for row in original:
 key=(row['ruleId'],row['caseId']);body=json.loads(saved[key]['rawJson']);e=row['expected']
 if 'error'in e and key[0].startswith('openfdd.econ-'):
  assert e.get('profileId','openfdd-economizer-postgres-16b34032-v1')=='openfdd-economizer-postgres-16b34032-v1'
  assert set(body)=={'error'}and{'code','path','message'}<=body['error'].keys()<={'code','path','message','sqlstate'}
  for k,val in e['error'].items():eq(body['error'][k],val)
 else:eq(body,e)
s6=set(saved)-{(x['ruleId'],x['caseId'])for x in original};assert len(s6)==159
r={'scope':'Saved-only default97/3405 schema/membership/digest/allpass and950 original complete/declarativeerror comparisons;159additional raw saved, older2296 normalregression only','runtime':v,'rules':97,'cases':3405,'digest':digest,'rawCaptured':1109,'independent950Compared':950,'ordinaryReportSha256':hashlib.sha256(report.read_bytes()).hexdigest(),'noCandidateCalls':True}
(O/(v+'-saved-report-receipt.json')).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
