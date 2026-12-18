from pathlib import Path
import json, hashlib, struct, math
root=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
base=Path('/tmp/oba-r12-final-default-qualification-20261217/corrected1')
orig=json.loads((base/'original950-inputs-before.json').read_bytes())
for rel,sha in orig['sourceFiles'].items():
 assert hashlib.sha256((root/rel).read_bytes()).hexdigest()==sha,rel
counts={'completeBodies':0,'declaredErrors':0,'binary64Comparisons':0,'negativeZeroComparisons':0}
def unique(pairs):
 d={}
 for k,v in pairs:
  assert k not in d,k
  d[k]=v
 return d
def loads(s):
 return json.loads(s,parse_int=float,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def eq(a,e,where=''):
 if type(e) is float:
  assert type(a) is float and math.isfinite(a) and struct.pack('>d',a)==struct.pack('>d',e),where
  counts['binary64Comparisons']+=1
  if e==0 and math.copysign(1,e)<0:counts['negativeZeroComparisons']+=1
 elif isinstance(e,dict):
  assert isinstance(a,dict) and a.keys()==e.keys(),where
  for k in e:eq(a[k],e[k],where+'/'+k)
 elif isinstance(e,list):
  assert isinstance(a,list) and len(a)==len(e),where
  for i,(x,y) in enumerate(zip(a,e)):eq(x,y,where+'/'+str(i))
 else:assert type(a) is type(e) and a==e,where
raw=json.loads((base/'current-normal97-actuals-first.json').read_bytes())
by={(r['ruleId'],r['caseId']):r for r in raw};assert len(raw)==len(by)==1109
assert len(orig['records'])==950
seen=set()
for r in orig['records']:
 key=(r['ruleId'],r['caseId']);assert key not in seen;seen.add(key)
 directory=root/'rules/openfdd'/r['ruleId'].removeprefix('openfdd.')/'vectors'/r['caseId']
 p=directory/'expected.json'
 if p.is_file():e=loads(p.read_bytes())
 else:
  case=loads((directory/'case.json').read_bytes());assert case['case_id']==r['caseId'];e=case['expected']
 # The transport ledger's expected body must equal the original canonical authority.
 eq(loads(json.dumps(r['expected'])),e,'expected-custody/'+str(key))
 body=loads(by[key]['rawJson'])
 if 'error' in e and key[0].startswith('openfdd.econ-'):
  assert set(body)=={'error'}
  assert {'code','path','message'}<=body['error'].keys()<={'code','path','message','sqlstate'}
  for k,v in e['error'].items():eq(body['error'][k],v,'error/'+k)
  counts['declaredErrors']+=1
 else:eq(body,e,str(key));counts['completeBodies']+=1
out=root/'docs/evidence/current-normal-reports-20261217/_generated/r-current-parent-saved-review.json'
out.write_text(json.dumps({'passed':True,'sourceFilesExact':len(orig['sourceFiles']),'supportedRawCaptured':len(raw),'originalCasesCompared':len(seen),'counts':counts,'actualsSha256':hashlib.sha256((base/'current-normal97-actuals-first.json').read_bytes()).hexdigest(),'scope':'Independent parent stdlib review against original current canonical expected bytes; JSON kinds/key membership/order and finite binary64 bits including negative zero. ECON declared error fields compared, additional diagnostic message/sqlstate allowed. 159 additional raw and 2296 older regression-only cases are not added to independent950. No candidate imports/calls.'},indent=2)+'\n')
print(out);print(counts)
