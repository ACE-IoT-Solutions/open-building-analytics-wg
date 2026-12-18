"""Strict full saved-JSON comparisons only; no candidate/test/helper imports."""
from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent
F=P/'first/datetime-alignment-eleven'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def strict(actual,expected):
 assert type(actual)is type(expected),(actual,expected)
 if isinstance(actual,dict):
  assert set(actual)==set(expected)
  for k in actual:strict(actual[k],expected[k])
 elif isinstance(actual,list):
  assert len(actual)==len(expected)
  for a,e in zip(actual,expected,strict=True):strict(a,e)
 else:assert actual==expected,(actual,expected)
controls=json.loads((P/'controls.json').read_bytes())['controls']
messages=json.loads((P/'messages.json').read_bytes())['messages']
assert sha(P/'controls.json')=='54bbd768161191c08aaa94557991ddd9cdfb605a36ed045b13778d871fb5a98a'
assert sha(P/'messages.json')=='802b4a9d2e3b75f28a74c0afb99ecd0ce47659601e467ea94b6ea3bf724c1c8d'
raw=(F/'stdout').read_text();prefix='OBA_SENSOR_SPIKE_ALIGNMENT_ACTUAL\t'
rows=[json.loads(line[len(prefix):])for line in raw.splitlines()if line.startswith(prefix)]
assert len(rows)==33 and len(controls)==11
wanted=[]
for case in controls:
 wanted.append({'caseId':case['id'],'phase':'construction','result':{'variant':'Ok','construction':'Owned','unit':'Microseconds','ticks':[None if t is None else str(t)for t in case['sourceTicks']],'timezoneDisplay':'UTC','isNaive':False}})
 for phase,key in [('reindex','expectedReindex'),('assignment','expectedAssignment')]:
  e=case[key]
  body={'variant':'Err','error':e['error'],'sourceMessage':messages[e['error']]}if type(e)is dict else {'variant':'Ok','rows':e}
  wanted.append({'caseId':case['id'],'phase':phase,'result':body})
strict(rows,wanted)
assert json.loads((F/'exit.json').read_bytes())=={'exitCode':0}
for name in ('before-custody.json','post-custody.json'):
 checks=json.loads((F/name).read_bytes());assert len(checks)==10 and all(v is True for v in checks.values())
assert not(F/'stderr').read_bytes()
assert 'test result: ok. 1 passed; 0 failed;'in raw
assert json.loads((P/'first/complete.json').read_bytes())['cases']==11
result={'scope':'Saved data only, no rerun','verdict':'PASS','cases':11,'fullRawResultsCompared':33,'independentAlignmentResultsCompared':22,'constructorResultsCompared':11,'numericPrimitiveKindsStrict':True,'expectedTextFromIndependentLiteralSourceTable':True,'allTenCustodyChecksTrue':True,'stdoutSha256':sha(F/'stdout'),'stderrSha256':sha(F/'stderr'),'status':'Private alignment component only; not full SPIKE, sensor124 or SDK admission'}
(P/'saved-review-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
