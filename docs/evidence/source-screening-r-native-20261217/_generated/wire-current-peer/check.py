"""Saved-only strict JSON/body/membership checks; no R or evaluator imports."""
from pathlib import Path
import json,struct,hashlib,math
P=Path('/tmp/oba-r-s6-wire-current-proof-20261217');R=P/'positive-context'
OUT=Path('/tmp/oba-r-s6-wire-current-independent-review-20261217');pins={}
def sha(b):return hashlib.sha256(b).hexdigest()
def pairs(items):
 d={}
 for k,v in items:
  if k in d:raise ValueError('Duplicate JSON key '+k)
  d[k]=v
 return d
def loads(s):return json.loads(s,object_pairs_hook=pairs,parse_constant=lambda s:(_ for _ in ()).throw(ValueError(s)))
def load(p):
 b=p.read_bytes();pins[str(p)]=sha(b);return loads(b)
def same(a,b):
 if b is None or type(b) in (bool,str):return type(a) is type(b) and a==b
 if type(b) in (int,float):return type(a) in (int,float) and math.isfinite(a) and struct.pack('>d',a)==struct.pack('>d',b)
 if type(b) is list:return type(a) is list and len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
 return type(a) is dict and set(a)==set(b) and all(same(a[k],b[k]) for k in b)
index=R/'docs/evidence/source-screening-native-admission/_generated/requests.jsonl'
assert sha(index.read_bytes())=='9d07db12630216f3d4506cbb2b2ecf66fe88ee414f30dc9b2b8f8a0df4e59fae'
original=[loads(line) for line in index.read_bytes().splitlines()]
assert len(original)==183 and len({(r['ruleId'],r['caseId']) for r in original})==183
by_id={(r['ruleId'],r['caseId']):r for r in original};expectations={}
for r in original:
 b=(R/r['expectedPath']).read_bytes();assert sha(b)==r['expectedSha256'];expectations[r['ruleId'],r['caseId']]=loads(b)
full=errors=0
def compare(record,wanted):
 global full,errors
 assert set(record)=={'rawJson','value'}
 actual=loads(record['rawJson']);assert same(actual,record['value'])
 if 'error' in wanted:
  assert set(actual)=={'error'} and type(actual['error']) is dict
  for key,value in wanted['error'].items():assert key in actual['error'] and same(actual['error'][key],value),(key,actual)
  errors+=1
 else:
  assert set(actual)=={'profileId','raw','confirmed','summary','sourceSummary'}
  assert same(actual,wanted);full+=1
 return actual
scopes={};setup_failure=None
for name in ['json-text','json-raw','json-classjson','csv-text','csv-raw']:
 directory=P/('r-s6-wire-first-'+name)
 if name=='csv-raw':
  prefix=load(directory/'progress.json')['completed'];good=[r for r in prefix if r['pass'] is True]
  bad=[r for r in prefix if r['pass'] is not True];assert len(good)==163 and len(bad)==1
  setup_failure=load(directory/bad[0]['observed']);assert 'unexpectedCondition' in setup_failure
  assert bad[0]['observed']=='163.json' and 'cannot open the connection' in setup_failure['unexpectedCondition']['message']
  resume=P/'r-s6-wire-resumed-csv-raw';complete=load(resume/'complete.json')
  assert complete['cases']==20 and complete['functions']==460 and complete['allPassed'] is True
  rows=[(directory,r) for r in good]+[(resume,r) for r in complete['completed']]
 else:
  complete=load(directory/'complete.json');assert complete['cases']==183 and complete['functions']==460 and complete['allPassed'] is True
  rows=[(directory,r) for r in complete['completed']]
 assert len(rows)==183 and [(r['ruleId'],r['caseId']) for _,r in rows]==list(by_id)
 for directory,r in rows:
  key=r['ruleId'],r['caseId'];source=by_id[key]
  assert r['pass'] is True and r['differences']==[]
  assert r['expectedPath']==source['expectedPath'] and r['expectedSha256']==source['expectedSha256']
  compare(load(directory/r['observed']),expectations[key])
 scopes[name]={'cases':183,'fullBodies':179,'sourceErrorProjections':4}
assert (full,errors)==(895,20)
controls=load(R/'docs/evidence/source-screening-r-native-20261217/_generated/wire-transforms/controls.json')['records']
complete=load(P/'r-s6-wire-transforms-first/complete.json');assert complete['cases']==54 and complete['routeCalls']==90
transforms={(r['ruleId'],r['variant'],route):r for r in controls for route in r['routes']}
assert len(transforms)==90 and len(complete['completed'])==90
assert {(r['ruleId'],r['variant'],r['route']) for r in complete['completed']}==set(transforms)
for row in complete['completed']:
 assert row['pass'] is True and row['differences']==[]
 control=transforms[row['ruleId'],row['variant'],row['route']]
 wanted={'error':control['expectedError']} if 'expectedError' in control else load(R/control['expectedPath'])
 compare(load(P/'r-s6-wire-transforms-first'/row['observed']),wanted)
transform_full=full-895;transform_errors=errors-20
assert (transform_full,transform_errors)==(78,12)
producer=[];producer_ids=[]
for label in ['ahu','other']:
 report=load(P/f'r-s6-wire-producer-first-{label}.json')
 actuals=load(P/f'r-s6-wire-producer-first-{label}-actuals.json')
 assert report['language']=='r' and len(report['results'])==len(actuals)
 for row,actual in zip(report['results'],actuals):
  key=row['ruleId'],row['caseId'];assert key==(actual['ruleId'],actual['caseId'])
  assert row['pass'] is True and row['differences']==[] and row['level']==2
  assert row['runtimeVersion']=='R version 4.6.2 (2026-10-29)' and row['implementationVersion']=='0.1.0'
  compare({'rawJson':actual['rawJson'],'value':actual['sourceScreeningExecution']},expectations[key])
  config=loads(actual['configurationJson']);assert set(config)=={'params','screeningBinding'}
  assert same(config['screeningBinding'],by_id[key]['screeningBinding'])
  producer_ids.append(key)
 producer.append({'label':label,'cases':len(actuals),'corpusDigest':report['corpusDigest']})
canonical=[]
for path in sorted((R/'rules/openfdd').glob('*/vectors/**/case.json')):
 if path.parts[-4] in ['ahu-ducthi','ahu-satdev','ahu-simul','cmd-1','dmp-1','vlv-1']:
  case=loads(path.read_bytes());canonical.append(('openfdd.'+path.parts[-4],case['id']))
assert len(canonical)==159 and len(producer_ids)==len(set(producer_ids))==159 and set(producer_ids)==set(canonical)
assert [r['cases'] for r in producer]==[79,80] and len({r['corpusDigest'] for r in producer})==1
guards=load(P/'r-s6-wire-default-unavailable.json')
assert guards['callerTouches']==0 and len(guards['guards'])==30
assert len({(r['ruleId'],r['method']) for r in guards['guards']})==30
for row in guards['guards']:
 if 'rawJson' in row:
  assert same(loads(row['rawJson']),row['actual'])
  e=row['actual']['error'];assert set(e)=={'code','path','message','sourceSqlState','classification'}
  assert e['code']=='not_implemented' and e['path']=='/ruleId' and e['sourceSqlState'] is None and e['classification'] is None
 else:assert row['actual']['classes']==['oba_not_implemented','error','condition']
manifests={};source_counts={}
for mode in ['default','positive']:
 m=load(P/f'r-s6-wire-{mode}-library/openbuildinganalytics/source-manifest.json')
 assert len(m['functions'])==460 and len(m['files'])==976
 for path,wanted in m['files'].items():assert sha((P/f'{mode}-context'/path).read_bytes())==wanted,path
 assert same(m,load(P/f'{mode}-context/packages/r/inst/source-manifest.json'))
 manifests[mode]=m;source_counts[mode]=len(m['files'])
assert same(manifests['default']['functions'],manifests['positive']['functions'])
default_r=P/'default-context/packages/r/R';positive_r=P/'positive-context/packages/r/R'
assert {f.name:sha(f.read_bytes()) for f in default_r.glob('*.R')}=={f.name:sha(f.read_bytes()) for f in positive_r.glob('*.R')}
assert (P/'default-context/packages/r/NAMESPACE').read_bytes()==(P/'positive-context/packages/r/NAMESPACE').read_bytes()
changes=load(P/'metadata-only-fixture/changes.json');assert len(changes)==6
for change in changes:
 rule=change['ruleId'];slug=rule[8:]
 before_path=P/'default-context/rules/openfdd'/slug/'card.yaml'
 after_path=P/'positive-context/rules/openfdd'/slug/'card.yaml'
 before=load(before_path);after=load(after_path)
 assert sha(before_path.read_bytes())==change['sourceSha256'] and sha(after_path.read_bytes())==change['fixtureSha256']
 assert same(before['implementations']['r'],change['before']) and same(after['implementations']['r'],change['after'])
 cap=dict(change['after']);cap['status']=change['before']['status'];cap['path']=change['before']['path'];assert same(cap,change['before'])
 assert after['implementations']['r']['status']=='implemented' and after['implementations']['r']['path']=='packages/r/R/screening-engine.R'
 after['implementations']['r']=before['implementations']['r'];assert same(after,before)
 for mode,body in [('default',before_path.read_bytes()),('positive',after_path.read_bytes())]:
  assert (P/f'{mode}-context/packages/r/inst/cards'/f'{rule}.json').read_bytes()==body
  assert (P/f'r-s6-wire-{mode}-library/openbuildinganalytics/cards'/f'{rule}.json').read_bytes()==body
checklog=P/'r-s6-wire-default-build/openbuildinganalytics.Rcheck/00check.log'
assert 'Status: OK' in checklog.read_text();pins[str(checklog)]=sha(checklog.read_bytes())
result={'decision':'SAVED CLEAR current R wire scopes only','originalAuthorityIndexSha256':sha(index.read_bytes()),'carriers':scopes,'originalFullBodyComparisons':895,'originalSourceErrorProjections':20,'csvRawPrefixPass':163,'csvRawSetupFailurePreserved':'r-s6-wire-first-csv-raw/163.json','csvRawResumePass':20,'transformsUnique':54,'transformRouteCalls':90,'transformFullBodyReuses':transform_full,'transformIdentityRefusals':transform_errors,'canonicalProducer':producer,'canonicalUniqueMembership':159,'defaultNimGuards':30,'callerTouches':0,'sourceContexts976FilesEach':source_counts,'identicalNamespaceFunctionPins':460,'sixCardDeltaOnly':['implementations.r.status','implementations.r.path'],'defaultRcheck':'Status: OK','pins':pins,'limitations':['No R/evaluator/candidate/backend replay/imports.','183 independent histories exercised through five carriers, not915 independent scientific cases.','Original four error expectations own limited code/SQLSTATE/classification fields, not complete error goldens.','Transform54/90 source-invariant expected reuse, not new independent fault answers.','Prefix159 producer report schemas/digests require separate actual currentness/schema review; no full85 report credit here.','Manifest function pins compared; no independent runtime namespace execution by reviewer.','Current observer source includes resume argument/CSV prevalidation added after preserved first missing-input failure.','Public wire execution scope R4.6.2 only; prior private4.5.3 does not qualify new wire routes.']}
(OUT/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS original915(895full+20limitederrors), transformed90(78full+12identity),canonical159full,30NIM,source976x2/functions460/sixcapdelta; no replay')
