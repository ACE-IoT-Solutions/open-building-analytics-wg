"""Closed-file bytes only; no pickle loading, original imports or target calls."""
from pathlib import Path
import gzip,hashlib,json,os,stat
B=Path(__file__).resolve().parent
D=B/'overlay/docs/evidence/vav2-source-oracle-20261219'
G=D/'_generated';O=G/'objects';O.mkdir(parents=True)
names=[
'oba-openfdd-vav2-next-batch-source-plan-20261219',
'oba-vav2-original7-oracle-precall-20261219',
'oba-vav2-original14-independent-source-peer-20261219',
'oba-vav2-original14-root-outer-independent-source-peer-20261219',
'oba-vav2-original14-oracle-first-20261219',
'oba-vav2-original14-oracle-outer-first-20261219',
'oba-vav2-original14-root-supervisor-20261219',
'oba-vav2-original14-firstfailure-independent-saved-peer-20261219',
'oba-vav2-original14-confirm-default-failure-diagnosis-20261219',
]
def h(b):return hashlib.sha256(b).hexdigest()
def put(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
selected=[];excluded=[]
for n in names:
 root=Path('/tmp')/n
 for p in sorted(root.rglob('*')):
  if p.is_dir() and not p.is_symlink():continue
  info=p.lstat()
  assert stat.S_ISREG(info.st_mode),str(p)
  b=p.read_bytes();r={'source':str(p),'logical':n+'/'+str(p.relative_to(root)),'sha256':h(b),'bytes':len(b),'mode':stat.S_IMODE(info.st_mode)}
  if '__pycache__' in p.parts or p.suffix in {'.pyc','.pyo'}:
   excluded.append(dict(r,reason='Disposable bytecode; source retained'))
  else:selected.append(r)
put(G/'SOURCE-SELECTION.json',selected)
os.chmod(G/'SOURCE-SELECTION.json',0o444)
logical=[]
for r in selected:
 b=Path(r['source']).read_bytes();assert h(b)==r['sha256']
 # No full private process map was captured by this protocol. Unknown OS values
 # are hashes only; the explicit command environment is a public declaration.
 if r['source'].endswith('.json'):
  value=json.loads(b)
  def private_map(v):
   if type(v) is dict:return '__CF_USER_TEXT_ENCODING' in v or any(private_map(x) for x in v.values())
   if type(v) is list:return any(private_map(x) for x in v)
   return False
  # Environment-before-assert includes an unknown-name/hash descriptor, not its
  # value. It is separately checked below rather than rejecting its key name.
  if private_map(value):
   assert Path(r['source']).name=='environment-before-assert.json'
   unknown=value['unexpectedNamesAndValuePins']
   assert all(type(x) is dict and set(x)=={'bytes','sha256'} for x in unknown.values())
 p=O/(r['sha256']+'.gz')
 if not p.exists():
  with p.open('wb') as out:
   with gzip.GzipFile(filename='',mode='wb',fileobj=out,mtime=0,compresslevel=9) as stream:stream.write(b)
  os.chmod(p,0o444)
 packed=p.read_bytes();assert gzip.decompress(packed)==b
 logical.append(dict(r,stored=str(p.relative_to(D)),storedSHA256=h(packed),storedBytes=len(packed),storedMode=292,encoding='gzip/mtime0/empty-name'))
put(G/'COPY-INDEX.json',{'logicalFiles':logical,'uniqueObjects':len(list(O.iterdir())),'sourceSelectionSHA256':h((G/'SOURCE-SELECTION.json').read_bytes())})
put(G/'EXCLUSIONS.json',{'disposableCaches':excluded,'externalOriginalSourceAndDependencies':'Pinned and inventoried in original packet. No closure, provider/runtime binary or product binary copied.','privateEnvironmentPolicy':'Explicit declared11 environment keys are public. Unrecognized OS mapping values were captured only as size/hash in the actual protocol; no full private environment contents copied.'})
prefix=Path('/tmp/oba-vav2-original14-oracle-first-20261219/healthy')
refs=[]
for n in ['request-original.json','original-call.pickle','original-to-dict.pickle','body-before-observer-projection.pickle','actual-full.json','stages/00006-runner._params_for_rule-return.pickle','stages/00008-runner._confirm_seconds-return.pickle']:
 p=prefix/n;b=p.read_bytes();refs.append({'path':str(p),'sha256':h(b),'bytes':len(b),'mode':stat.S_IMODE(p.stat().st_mode)})
put(G/'SAVED-PREFIX-REFERENCE.json',{'actualOriginalCalls':1,'case':'healthy','cohort':'raw labels/apply_qualityFalse','resolvedConfirmationSeconds':900.0,'failedHandHypothesisSeconds':300.0,'campaignPassed':False,'futureComposite':'May be referenced by a separately reviewed future plan as 1 saved plus 14 new actual observations; no future call, full golden, manufacture or qualification is asserted here.','prefix':refs,'independentSavedReceiptSHA256':'0355f8140a099929f8ecdf7090b4f3f12b44f4c3bc55b2fff9e1d4e7565ee70b','authorDiagnosisReceiptSHA256':h(Path('/tmp/oba-vav2-original14-confirm-default-failure-diagnosis-20261219/receipt.json').read_bytes())})
print(json.dumps({'logicalFiles':len(logical),'uniqueObjects':len(list(O.iterdir())),'storedBytes':sum(p.stat().st_size for p in O.iterdir()),'excludedCaches':len(excluded)}))
