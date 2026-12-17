from pathlib import Path
import hashlib,json,struct,subprocess,math
from jsonschema import Draft202012Validator
from referencing import Registry,Resource
out=Path(__file__).resolve().parent
proof=Path('/tmp/oba-chw-browser-first-qualification-20261217')
root=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
ref='df99a9799b7c2ca159c3990c869c1a5068d8b5f5'
sha=lambda b:hashlib.sha256(b).hexdigest()
def unique(pairs):
 result={}
 for k,v in pairs:
  if k in result:raise ValueError('duplicate '+k)
  result[k]=v
 return result
def load(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def git(p):return subprocess.check_output(['git','show',ref+':'+p],cwd=root)
assert (proof/'source-ref.txt').read_text().strip()==ref
before=load((proof/'source-before.json').read_bytes());after=load((proof/'source-after.json').read_bytes());assert before==after and len(before)==2543
for name,pin in before.items():
 b=(root/name).read_bytes();assert len(b)==pin['bytes'] and sha(b)==pin['sha256'],name
art=load((proof/'build-artifacts.json').read_bytes());assert art['sourceDrift']==[] and art['sourceFiles']==2543
for name,pin in art['package'].items():
 b=(proof/'pkg'/name).read_bytes();assert len(b)==pin['bytes'] and sha(b)==pin['sha256'],name
assert sha((proof/'actual-binaries/oba-wasm-pre-bindgen-rust185.wasm').read_bytes())==art['preBindgenSha256']
assert sha((proof/'pkg/oba_wasm_bg.wasm').read_bytes())=='31b1a624d31e5fb2a4368c59d54f68b84c3762967269a7f7e32d7fd7254cfdd2'
assert load((proof/'build-exit.json').read_bytes())['exitCode']==0
cmd=load((proof/'build-command.json').read_bytes());env=cmd['environment'];assert env['RUSTUP_TOOLCHAIN']=='1.85.0' and env['CARGO_NET_OFFLINE']=='true' and env['CARGO_INCREMENTAL']=='0'
assert '--locked' in cmd['argv'] and '--offline' in cmd['argv'] and '--mode' in cmd['argv'] and 'no-install' in cmd['argv']
tools=load((proof/'tool-identities.json').read_bytes())
for name,pin in tools.items():
 assert pin['exitCode']==0
 assert sha(Path(pin['path']).read_bytes())==pin['sha256'],name
assert 'rustc 1.85.0' in tools['rustc']['stdout'] and 'wasm-pack 0.15.1' in tools['wasm-pack']['stdout']
schemas={};resources=[]
paths=subprocess.check_output(['git','ls-tree','-r','--name-only',ref,'spec/chw-low-delta/v1'],cwd=root,text=True).splitlines()
for p in paths:
 if p.endswith('.schema.json'):
  s=load(git(p));schemas[Path(p).name]=s;resources.append((s['$id'],Resource.from_contents(s)))
registry=Registry().with_resources(resources)
response=Draft202012Validator(schemas['response.schema.json'],registry=registry)
diagnostic=Draft202012Validator(schemas['diagnostic.schema.json'],registry=registry)
manifest=load(git('spec/evaluation-profiles/_generated/chw1-aggregate-v1.json'))
assert len(manifest['cases'])==66
progress=load((proof/'direct-progress.json').read_bytes());assert len(progress)==143 and len({x['id'] for x in progress})==143
actual_files={p.name.removesuffix('.json') for p in (proof/'direct-first').glob('*.json')}
assert actual_files=={x['id'] for x in progress}
byid={x['id']:x for x in progress}
for row in progress:assert sha((proof/'direct-first'/(row['id']+'.json')).read_bytes())==row['sha256']
kind_differences=[]
def same(a,b,p=''):
 if isinstance(b,dict):
  assert type(a)is dict and a.keys()==b.keys(),('object',p)
  for k in b:same(a[k],b[k],p+'/'+k)
 elif isinstance(b,list):
  assert type(a)is list and len(a)==len(b),('array',p)
  for i,x in enumerate(b):same(a[i],x,p+'/'+str(i))
 elif type(b)in(int,float):
  assert type(a)in(int,float) and math.isfinite(a) and math.isfinite(b)
  if type(a)is int and type(b)is int:assert a==b,('integer',p)
  assert struct.pack('>d',float(a))==struct.pack('>d',float(b)),('number',p)
  if type(a)is not type(b):kind_differences.append(p)
 else:assert type(a)is type(b) and a==b,('scalar',p)
records=[]
for member in manifest['cases']:
 cid=member['caseId'];request=git(member['request']['path']);expected_raw=git(member['expected']['path'])
 assert sha(request)==member['request']['sha256'] and sha(expected_raw)==member['expected']['sha256']
 expected=load(expected_raw);pair=[]
 for lane in ['bytes','text']:
  identity=lane+'-'+cid;raw=(proof/'direct-first'/(identity+'.json')).read_bytes();actual=load(raw);row=byid[identity]
  assert row['caseId']==cid and row['requestSha256']==sha(request) and row['expectedSha256']==sha(expected_raw)
  same(actual,expected,identity);(diagnostic if 'error' in actual else response).validate(actual);pair.append(raw)
 assert pair[0]==pair[1]
 records.append({'caseId':cid,'requestSha256':sha(request),'expectedSha256':sha(expected_raw),'actualSha256':sha(pair[0]),'fullBoth':True,'wireEqual':True})
controls=load((proof/'hand-controls.json').read_bytes())['controls'];assert len(controls)==10
hand=[]
for c in controls:
 a=load((proof/'direct-first'/(c['id']+'.json')).read_bytes());diagnostic.validate(a)
 assert a['profileId']=='openfdd-chw-low-dt-postgres-16b34032-v1' and a['ruleId']=='openfdd.chw-1'
 assert a['error']['code']==c['expectedCode'] and a['error']['path']==c['expectedPath']
 hand.append({'id':c['id'],'codePathAndSchema':True,'scope':'Not independent full-body goldens'})
offset=load((proof/'direct-first/offset-view.json').read_bytes());healthy=load(git('rules/openfdd/chw-1/native-vectors/healthy/expected.json'))
same(offset,healthy,'offset-view');response.validate(offset)
receipt=load((proof/'direct-receipt.json').read_bytes())
assert receipt['cases']==66 and receipt['completeNativeBodies']==143 and receipt['literalWirePairsEqual']==66 and receipt['handNegativeControls']==10 and receipt['poisonedPropertyAccesses']==0
assert (proof/'direct-first/generic-route.txt').read_text()==receipt['genericRoute'] and 'not_implemented' in receipt['genericRoute']
assert set(byid)=={lane+'-'+c['caseId'] for c in manifest['cases'] for lane in ['bytes','text']}|{c['id'] for c in controls}|{'offset-view'}
result={'decision':'SAVED_ONLY_CLEAR','source':ref,'wasmSha256':receipt['wasmSha256'],'sourceFiles':len(before),'sourceDrift':0,'packageFiles':len(art['package']),'toolBinariesChecked':list(tools),'wholeExpectedBodies':132,'wirePairs':66,'handCodePathAndSchema':hand,'offsetWholeExpectedBodies':1,'schemas':'Independent Draft202012Validator with local registered schemas fetched from df99; no network resolver','numberKindDifferences':kind_differences,'corpus':records,'getterZeroScope':'Saved author counter0 plus retained driver asserts after every control/generic and completed143 ledger; reviewer did not replay getters','generic':'Globalnotimplemented retained; no profile credit in genericroute','noEvaluatorRerun':True,'limitations':['DirectWASM only, no worker/browser/physical unavailable variant/performance evidence','10later hand controls own code/path+schema, not10fullbody independentgoldens']}
(out/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['decision','sourceFiles','sourceDrift','packageFiles','wholeExpectedBodies','wirePairs','offsetWholeExpectedBodies','numberKindDifferences']}))
