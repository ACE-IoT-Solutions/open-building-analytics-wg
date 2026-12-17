"""Saved report/membership/body and first-observer addendum, no R/evaluator calls."""
from pathlib import Path
import json,struct,math,hashlib
from jsonschema import Draft202012Validator
P=Path('/tmp/oba-r-s6-wire-current-proof-20261217');R=P/'positive-context'
O=Path('/tmp/oba-r-s6-wire-current-independent-review-20261217')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def same(a,b):
 if b is None or type(b) in (bool,str):return type(a) is type(b) and a==b
 if type(b) in (int,float):return type(a) in (int,float) and math.isfinite(a) and struct.pack('>d',a)==struct.pack('>d',b)
 if type(b) is list:return type(a) is list and len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
 return type(a) is dict and set(a)==set(b) and all(same(a[k],b[k]) for k in b)
load=lambda p:json.loads(p.read_bytes())
report_path=P/'r-s6-wire-producer-current85.json';report=load(report_path)
Draft202012Validator(load(R/'conformance/results.schema.json')).validate(report)
assert report['language']=='r' and report['corpusDigest']=='01d6e22bf781c578ca1959c6bd0847b179d324f897c5d9f90e23d7d15ede5e48'
rows=report['results'];ids=[(r['ruleId'],r['caseId']) for r in rows]
assert len(rows)==len(set(ids))==2455
for r in rows:assert r['pass'] is True and r['differences']==[] and r['level']==2 and r['implementationVersion']=='0.1.0' and r['runtimeVersion']=='R version 4.6.2 (2026-10-29)'
prior=load(Path('/tmp/oba-r-s6-public-normal79-proof-20261217/r.json'))
old={(r['ruleId'],r['caseId']) for r in prior['results']};assert len(old)==2296
canon={}
for slug in ['ahu-ducthi','ahu-satdev','ahu-simul','cmd-1','dmp-1','vlv-1']:
 for f in (R/'rules/openfdd'/slug/'vectors').rglob('case.json'):
  case=load(f);canon['openfdd.'+slug,case['id']]=load(f.parent/'expected.json')
assert len(canon)==159 and not old&set(canon) and set(ids)==old|set(canon)
admitted=[]
for f in (R/'packages/r/inst/cards').glob('*.json'):
 c=load(f)
 if c['implementations']['r']['status'] in ['implemented','verified']:admitted.append(c['id'])
assert len(admitted)==85 and {r['ruleId'] for r in rows}==set(admitted)
actual_path=P/'r-s6-wire-producer-current85-actuals.json';actuals=load(actual_path)
assert len(actuals)==159 and {(r['ruleId'],r['caseId']) for r in actuals}==set(canon)
for r in actuals:
 a=json.loads(r['rawJson']);assert same(a,r['sourceScreeningExecution']) and same(a,canon[r['ruleId'],r['caseId']])
first=Path('/tmp/oba-r-s6-wire-first-partial-20261217/wire_cohort.R')
context=R/'docs/evidence/source-screening-r-native-20261217/wire_cohort.R'
latest=P/'wire_cohort.R'
assert first.read_bytes()==context.read_bytes() and first.read_bytes()!=latest.read_bytes()
assert 'stopifnot(length(args) == 4L' in first.read_text()
assert 'first <- if (length(args) == 5L)' in latest.read_text()
result={'decision':'SAVED CLEAR full current85 and observer closure addendum','normal85':{'records':2455,'rules':85,'allLevel2Passed':True,'originalVerified79MembershipRetained':2296,'derivedCanonicalSixMembership':159,'corpusDigest':report['corpusDigest'],'reportSha256':sha(report_path),'sourceScreeningActualsSha256':sha(actual_path),'fullRaw159Matches':True},'firstObserver':{'externalSnapshotSha256':sha(first),'originalPositiveContextSame':True,'latestObserverSha256':sha(latest),'original4argsAndLaterResumeDistinct':True},'limits':['No R/backend/evaluator/candidate execution.','Digest matches Root independently computed positive-context witness; reviewer did not rerun digest helper.','Saved full bodies159 only; other2296 reviewed as actual report flags/membership, not independently reread native full responses.','Earlier observer-provenance limitation is now closed by actual retained original4arg bytes; original review/receipt preserved unchanged.']}
(O/'normal85-addendum-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS schema/current85:2455unique=prior2296+actualcanonical159,85physicalcaps;raw159full;original4argobserver preservedbyteequal')
