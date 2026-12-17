"""Saved-only strict JSON/body/membership checks; no R or evaluator imports."""
from pathlib import Path
import json,struct,hashlib,math
P=Path('/tmp/oba-r-s6-wire-previous-proof-20261217');R=P/'positive-context'
OUT=Path('/tmp/oba-r-s6-wire-previous-independent-review-20261217');pins={}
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

scopes={}
for name in ['json-text','json-raw','json-class-json','csv-text','csv-raw']:
 directory=P/('r-s6-wire-previous-'+name);complete=load(directory/'complete.json')
 assert complete['cases']==183 and complete['functions']==460 and complete['allPassed'] is True
 rows=complete['completed'];assert [(r['ruleId'],r['caseId']) for r in rows]==list(by_id)
 for r in rows:
  key=r['ruleId'],r['caseId'];source=by_id[key]
  assert r['pass'] is True and r['differences']==[]
  assert r['expectedPath']==source['expectedPath'] and r['expectedSha256']==source['expectedSha256']
  compare(load(directory/r['observed']),expectations[key])
 scopes[name]={'cases':183,'fullBodies':179,'sourceErrorProjections':4}
assert (full,errors)==(895,20)
controls=load(R/'docs/evidence/source-screening-r-native-20261217/_generated/wire-transforms/controls.json')['records']
complete=load(P/'r-s6-wire-previous-transforms/complete.json');assert complete['cases']==54 and complete['routeCalls']==90
transforms={(r['ruleId'],r['variant'],route):r for r in controls for route in r['routes']}
assert len(transforms)==90 and len(complete['completed'])==90
assert {(r['ruleId'],r['variant'],r['route']) for r in complete['completed']}==set(transforms)
for row in complete['completed']:
 assert row['pass'] is True and row['differences']==[]
 control=transforms[row['ruleId'],row['variant'],row['route']]
 wanted={'error':control['expectedError']} if 'expectedError' in control else load(R/control['expectedPath'])
 compare(load(P/'r-s6-wire-previous-transforms'/row['observed']),wanted)
assert (full-895,errors-20)==(78,12)
from jsonschema import Draft202012Validator
current=Path('/tmp/oba-r-s6-wire-current-proof-20261217')
report=load(P/'r-s6-wire-previous-normal85.json');current_report=load(current/'r-s6-wire-producer-current85.json')
Draft202012Validator(load(R/'conformance/results.schema.json')).validate(report)
assert report['language']=='r' and report['corpusDigest']==current_report['corpusDigest']=='01d6e22bf781c578ca1959c6bd0847b179d324f897c5d9f90e23d7d15ede5e48'
rows=report['results'];ids=[(r['ruleId'],r['caseId']) for r in rows]
assert len(rows)==len(set(ids))==2455 and ids==[(r['ruleId'],r['caseId']) for r in current_report['results']]
for r in rows:assert r['pass'] is True and r['differences']==[] and r['level']==2 and r['implementationVersion']=='0.1.0' and r['runtimeVersion']=='R version 4.5.3 (2026-03-11)'
canon={}
for slug in ['ahu-ducthi','ahu-satdev','ahu-simul','cmd-1','dmp-1','vlv-1']:
 for f in (R/'rules/openfdd'/slug/'vectors').rglob('case.json'):canon['openfdd.'+slug,load(f)['id']]=load(f.parent/'expected.json')
assert len(canon)==159
actuals=load(P/'r-s6-wire-previous-normal85-actuals.json');assert len(actuals)==159 and {(r['ruleId'],r['caseId']) for r in actuals}==set(canon)
for r in actuals:compare({'rawJson':r['rawJson'],'value':r['sourceScreeningExecution']},canon[r['ruleId'],r['caseId']])
admitted=[]
for f in (R/'packages/r/inst/cards').glob('*.json'):
 c=load(f)
 if c['implementations']['r']['status'] in ['implemented','verified']:admitted.append(c['id'])
assert len(admitted)==85 and {r['ruleId'] for r in rows}==set(admitted)
guards=load(P/'r-s6-wire-previous-unavailable.json');assert guards['callerTouches']==0 and len(guards['guards'])==30
assert len({(r['ruleId'],r['method']) for r in guards['guards']})==30
for r in guards['guards']:
 if 'rawJson' in r:
  assert same(loads(r['rawJson']),r['actual']);e=r['actual']['error'];assert set(e)=={'code','path','message','sourceSqlState','classification'}
  assert e['code']=='not_implemented' and e['path']=='/ruleId' and e['sourceSqlState'] is None and e['classification'] is None
 else:assert r['actual']['classes']==['oba_not_implemented','error','condition']
for mode in ['default','positive']:
 m=load(P/f'r-s6-wire-previous-{mode}-library/openbuildinganalytics/source-manifest.json')
 old=load(current/f'r-s6-wire-{mode}-library/openbuildinganalytics/source-manifest.json')
 assert m==old and len(m['files'])==976 and len(m['functions'])==460
 for path,wanted in m['files'].items():assert sha((P/f'{mode}-context'/path).read_bytes())==wanted,path
 before=current/f'r-s6-wire-{mode}-build/openbuildinganalytics_0.1.0.tar.gz'
 after=P/f'r-s6-wire-previous-{mode}-build/openbuildinganalytics_0.1.0.tar.gz'
 assert sha(before.read_bytes())==sha(after.read_bytes())
checklog=P/'r-s6-wire-previous-default-build/openbuildinganalytics.Rcheck/00check.log'
assert 'Status: OK' in checklog.read_text()
result={'decision':'SAVED CLEAR R4.5.3 wire/normal scopes','runtime':'R version4.5.3 (2026-03-11)','carriers':scopes,'original895FullPlus20LimitedSourceErrors':True,'transforms54RouteCalls90':{'fullReuse':78,'identityRefusals':12},'normal85':{'uniqueRows':2455,'rules':85,'orderedMembershipExactlyCurrent':True,'fullRawScreeningBodies':159,'corpusDigest':report['corpusDigest']},'defaultNimGuards':30,'callerTouches':0,'sourceManifest976FilesAnd460FunctionsEqualCurrentEachArm':True,'bothActualSourceTarsByteEqualCurrent':True,'defaultRcheckStatusOK':True,'pins':pins,'limits':['No R/backend/evaluator/parser-under-test execution or source mutation.','No separate positive Rcheck; actual positive install/carrier/producer output evidence.','Full85 old2296 have report membership/pass flags, not newfullbodycaptures.','Digest matched separately Root-verified positivecontext collector witness; helper not rerun.','183histories across5carriers not915independent scientific cases.','All sourceError projection scopes and previous dated firstfailures retained; no global admission.']}
(OUT/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS previous915(895full+20errors),90transforms,normal2455/85+159full,30NIM0touch,976source/460functions andbothTARsamecurrent; no replay')
