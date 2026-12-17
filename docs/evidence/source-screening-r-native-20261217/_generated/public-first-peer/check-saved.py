"""Independent saved-only three public route comparisons and artifact metadata."""
from pathlib import Path,PurePosixPath
import hashlib,json,struct,tarfile
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');B=Path('/tmp/oba-r-s6-public-proof-20261217');O=Path('/tmp/oba-r-s6-public-independent-review-20261217')
class Num(str):pass
def load(b):return json.loads(b,parse_int=Num,parse_float=Num)
def equal(a,b,path=''):
 if type(a)is Num or type(b)is Num:
  assert type(a)is type(b)is Num and struct.pack('>d',float(a))==struct.pack('>d',float(b)),(path,'number');return
 assert type(a)is type(b),(path,'kind')
 if type(b)is dict:
  assert a.keys()==b.keys(),(path,'keys')
  for k in b:equal(a[k],b[k],path+'/'+k)
 elif type(b)is list:
  assert len(a)==len(b),(path,'length')
  for i,(x,y)in enumerate(zip(a,b)):equal(x,y,path+'/'+str(i))
 else:assert a==b,(path,a,b)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
index=[json.loads(x)for x in(R/'docs/evidence/source-screening-native-admission/_generated/requests.jsonl').read_text().splitlines()];assert len(index)==183
manifests={};packages={};runtimes={};cards={};sourcebody={}
for arm in ['default','fixture']:
 archive=B/f'r-s6-public-{arm}-build/openbuildinganalytics_0.1.0.tar.gz';files={};seen=set()
 with tarfile.open(archive,'r|gz')as tar:
  for member in tar:
   p=PurePosixPath(member.name);assert not p.is_absolute()and '..'not in p.parts and member.name not in seen;seen.add(member.name);assert member.isdir()or member.isreg()
   if member.isreg():files[str(p.relative_to('openbuildinganalytics'))]=tar.extractfile(member).read()
 manifest=json.loads(files['inst/source-manifest.json']);manifests[arm]=manifest;packages[arm]=sha(archive.read_bytes())
 assert b'export(oba_run_screening)'in files['NAMESPACE']
 for relative,wanted in manifest['files'].items():
  if relative.startswith('packages/r/'):
   short=relative.removeprefix('packages/r/')
   if short in files and short!='DESCRIPTION':assert sha(files[short])==wanted,(arm,relative)
 cards[arm]={rid:json.loads(files['inst/cards/'+rid+'.json'])for rid in {x['ruleId']for x in index}}
 runtimes[arm]={name:sha(body)for name,body in files.items()if name.startswith('R/')}
 sourcebody[arm]=files
assert manifests['default']['functions']==manifests['fixture']['functions']
assert runtimes['default']==runtimes['fixture']
changes=read(Path('/tmp/oba-r-s6-public-fixture-metadata-20261217/changes.json'));assert len(changes)==6
for change in changes:
 rid=change['ruleId'];before=cards['default'][rid];after=cards['fixture'][rid];assert before['implementations']['r']==change['original']and after['implementations']['r']==change['fixture']
 original=read(R/'rules/openfdd'/rid.removeprefix('openfdd.')/'card.yaml');assert before==original
 before=dict(before,implementations=dict(before['implementations']));before['implementations']['r']=dict(before['implementations']['r'],status='implemented',path='packages/r/R/screening-engine.R');assert before==after
 assert sha(sourcebody['default']['inst/cards/'+rid+'.json'])==change['sourceSha256']and sha(sourcebody['fixture']['inst/cards/'+rid+'.json'])==change['fixtureSha256']
for relative,want in manifests['default']['files'].items():
 if manifests['fixture']['files'][relative]!=want:
  assert relative.startswith(('rules/openfdd/','packages/r/inst/cards/')),relative
  assert any(rid.removeprefix('openfdd.')in relative or rid in relative for rid in cards['default']),relative
routes={}
for mode in ['exact','generic','diagnostics']:
 folder=B/('r-s6-public-fixture-'+mode);complete=read(folder/'complete.json');assert complete['mode']==mode and complete['cases']==183 and complete['allPassed']is True
 assert len(complete['completed'])==183
 full=errors=0
 for i,(case,row)in enumerate(zip(index,complete['completed'])):
  assert row['ruleId']==case['ruleId']and row['caseId']==case['caseId']and row['pass']is True and row['expectedSha256']==case['expectedSha256']
  expected=(R/case['expectedPath']).read_bytes();assert sha(expected)==case['expectedSha256'];e=load(expected);a=load((folder/f'{i:03}.json').read_bytes())
  if 'error'in e:
   assert a.keys()=={'error'}
   for k,v in e['error'].items():equal(a['error'][k],v,'/error/'+k)
   errors+=1
  else:assert a.keys()=={'value'};equal(a['value'],e);full+=1
 assert(full,errors)==(179,4)
 routes[mode]={'uniqueCases':183,'fullFiveFieldComparisons':179,'originalErrorProjection':4,'completeSha256':sha((folder/'complete.json').read_bytes())}
unavailable=read(B/'r-s6-public-default-unavailable/unavailable.json');assert unavailable['callerTouches']==0 and len(unavailable['guards'])==18
assert {(r['method'],r['ruleId'])for r in unavailable['guards']}=={(method,rid)for method in ['oba_run_screening','oba_run','oba_run_with_diagnostics']for rid in cards['default']}
assert all('not_implemented'in r['failure']for r in unavailable['guards'])
# Retain source artifact bodies for independent ownership/priority review, without evaluating R.
for name in ['R/screening-api.R','R/screening-engine.R','R/api.R','R/openfdd_profile_public.R','NAMESPACE']:(O/('used-'+name.replace('/','-'))).write_bytes(sourcebody['default'][name])
result={'decision':'SAVED PUBLIC CANONICAL183x3 +DEFAULT18 CLEAR, separate source selector corner pending','routes':routes,'defaultNIMGuards':18,'callerTouches':0,'artifactsSha256':packages,'sameRuntimeRSourceAcrossPhysicalFixtures':True,'functionEntries':len(manifests['default']['functions']),'sixStatusPathOnlySemanticFixture':True,'limits':['One183 authority cohort through3 actual exported routes, not549 independent histories. Four errors perroute own only originalcode/SQLstate/classification.','Exact route returns5field envelope. Generic/diagnostics return dataframes; observer reconstructs5fields from raw/confirmed/attributes and separately asserts timestamps/emptydiagnostics/no sourceExecution. Saved outputs alone do not independently retain raw R attributes.','No new selector/physical-invalidcard/S3/JSON/CSV/UnicodeNUL/global or admission credit. No R/evaluator/backend replay by reviewer.']}
(O/'saved-receipt.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
