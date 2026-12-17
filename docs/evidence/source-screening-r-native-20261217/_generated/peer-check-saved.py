"""Saved-only original authority comparator; no author comparator/runtime imports."""
from pathlib import Path
from collections import Counter
import json,hashlib,struct,subprocess
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');B=Path('/tmp/oba-r-source-screening-first183-20261217');O=Path('/tmp/oba-r-source-screening-independent-review-20261217')
class Num(str):pass
def load(body):return json.loads(body,parse_int=Num,parse_float=Num)
def same(a,b,path=''):
 if type(a)is Num or type(b)is Num:
  assert type(a)is type(b)is Num,(path,'numeric kind')
  assert struct.pack('>d',float(a))==struct.pack('>d',float(b)),(path,'binary64',a,b);return
 assert type(a)is type(b),(path,'kind',type(a),type(b))
 if type(a)is dict:
  assert a.keys()==b.keys(),(path,'keys')
  for k in a:same(a[k],b[k],path+'/'+k)
 elif type(a)is list:
  assert len(a)==len(b),(path,'length')
  for i,(x,y)in enumerate(zip(a,b)):same(x,y,path+'/'+str(i))
 else:assert a==b,(path,a,b)
def sha(b):return hashlib.sha256(b).hexdigest()
indexpath='docs/evidence/source-screening-native-admission/_generated/requests.jsonl';raw=(R/indexpath).read_bytes();assert raw==subprocess.check_output(['git','-C',str(R),'show','27a911c0:'+indexpath])
index=[json.loads(x)for x in raw.splitlines()];assert len(index)==183 and len({(x['ruleId'],x['caseId'])for x in index})==183
complete=json.loads((B/'complete.json').read_bytes());assert complete['cases']==183 and complete['allPassed']is True and complete['sourceUnchanged']is True
assert len(complete['completed'])==183
before=json.loads((B/'before.json').read_bytes());assert before['source']==complete['source'];assert before['version']=='R version 4.6.2 (2026-10-29)'
for p,pin in before['source'].items():
 b=subprocess.check_output(['git','-C',str(R),'show','27a911c0:'+p]);assert sha(b)==pin['sha256']and len(b)==pin['bytes'];assert b==(R/p).read_bytes()
counts=Counter();full=errors=0;actualpins={};authoritypins={}
for i,(record,reported)in enumerate(zip(index,complete['completed'])):
 filename=f'{i:03}.json';a=(B/filename).read_bytes();observed=load(a);e=(R/record['expectedPath']).read_bytes();assert sha(e)==record['expectedSha256'];expected=load(e)
 assert e==subprocess.check_output(['git','-C',str(R),'show','27a911c0:'+record['expectedPath']])
 assert reported['observed']==filename and reported['ruleId']==record['ruleId']and reported['caseId']==record['caseId']and reported['pass']is True and reported['expectedPath']==record['expectedPath']and reported['expectedSha256']==record['expectedSha256']
 if 'error'in expected:
  assert observed.keys()=={'error'};assert reported['scope']=='original-code-sqlstate-classification-projection'
  assert expected['error'].keys()=={'code','sourceSqlState','classification'}
  assert observed['error'].keys()=={'code','path','message','sourceSqlState','classification'}
  for k,v in expected['error'].items():same(observed['error'][k],v,'/error/'+k)
  errors+=1
 else:
  assert observed.keys()=={'value'};assert expected.keys()=={'profileId','raw','confirmed','summary','sourceSummary'}
  same(observed['value'],expected);assert reported['scope']=='complete-five-field-envelope';full+=1
 counts[record['ruleId']]+=1;actualpins[filename]=sha(a);authoritypins[record['expectedPath']]=sha(e)
assert full==179 and errors==4
manifestpath='packages/r/inst/source-screening/manifest.json';mb=(R/manifestpath).read_bytes();assert sha(mb)=='30ebd6ca1b813d60410eb6ab8089d37ee5bd272dd3bb10c4c89613c0bf0b5ad7';manifest=json.loads(mb);assert len(manifest['bindings'])==6
for row in manifest['bindings']:
 b=(R/'packages/r/inst/source-screening'/row['file']).read_bytes();assert sha(b)==row['sha256'];assert b==(R/row['metadataSource']).read_bytes()
sqlpins=json.loads((R/'docs/evidence/source-screening-r-native-20261217/_generated/sql-source-pins.json').read_bytes())['sha256']
for p,h in sqlpins.items():assert sha((R/p).read_bytes())==h
out={'decision':'SAVED OUTPUT/SOURCE CUSTODY CLEAR for private first183 scope','source':'27a911c0','rules':dict(counts),'fullFiveFieldEnvelopes':full,'errorCodeSqlstateClassificationOnly':errors,'indexSha256':sha(raw),'actualPins':actualpins,'authorityPins':authoritypins,'elevenSourceFilesExactGitBeforeAfter':True,'sixBindingCopiesExactOriginal':True,'sixSQLSourcePinsExact':True,'runtime':before['version'],'limitations':['No R/backend/evaluator replay, package generation/install, public route or physical availability qualification by reviewer.','179 full-envelope and4 limited-error projections, not183 full error messages/paths or arbitrary malformed typed inputs.','Numeric JSON kind and binary64/sign preserved; sourceSummary decimal strings compared byte-for-byte as strings.','Private source is not yet a hardened untrusted typed/lexical API; current six R cards remain NIM.']}
(O/'saved-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items()if k not in ['actualPins','authorityPins']},indent=2))
