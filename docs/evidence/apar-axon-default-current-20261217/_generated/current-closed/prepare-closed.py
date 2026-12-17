from pathlib import Path
import hashlib,json,shutil,subprocess,re,runpy
from unittest.mock import patch
O=Path(__file__).resolve().parent;FIRST=Path('/tmp/oba-apar-axon-default-current-first-20261217');OLD=FIRST/'source';ROOT=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216').resolve();S=O/'source';HEAD='140fb2ce8cf627c36282aa4404be119e1e1e76c4';H=lambda b:hashlib.sha256(b).hexdigest()
assert shutil.disk_usage(O).free>=3*1024**3
# The first qualified-but-sparse source/report remains untouched.
shutil.copytree(OLD,S,ignore=shutil.ignore_patterns('build','lib','__pycache__','*.pyc','.pytest_cache'))
art=json.loads((FIRST/'actual-build-artifacts.json').read_bytes())
for rel,pin in art.items():
 p=OLD/'packages/axon'/rel;assert H(p.read_bytes())==pin['sha256'];q=S/'packages/axon'/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
peer=Path('/tmp/oba-apar-axon-default-current-independent-review-20261217/digest-file-difference.json');delta=json.loads(peer.read_bytes());assert len(delta['rootOnly'])==98 and delta['sourceOnly']=={}
added=[]
for rel,pin in sorted(delta['rootOnly'].items()):
 raw=subprocess.check_output(['git','show',HEAD+':'+rel],cwd=ROOT);assert H(raw)==pin and raw==(ROOT/rel).read_bytes();q=S/rel;assert not q.exists();q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);added.append({'path':rel,'sha256':pin,'bytes':len(raw),'source':'exact frozen140fb Git blob'})
(O/'added98.json').write_text(json.dumps(added,indent=2)+'\n');shutil.copy2(peer,O/'independent-first-context-delta.json')
# Compare full generated source outside function blocks, then every function body.
rel='packages/axon/src/xeto/aceiot.oba/funcs.xeto';old=(ROOT/rel).read_text();new=(S/rel).read_text();pattern=re.compile(r'(?ms)^  ([A-Za-z][A-Za-z0-9]*): Func <\n.*?^  > \{[^\n]*\}')
a={m[1]:m[0] for m in pattern.finditer(old)};b={m[1]:m[0] for m in pattern.finditer(new)};assert a.keys()==b.keys();assert pattern.sub(lambda m:m[1],old)==pattern.sub(lambda m:m[1],new)
changed=[k for k in a if a[k]!=b[k]];assert set(changed)=={f'obaAparDeclared{i:02}' for i in range(1,29)}
def constant(block):
 line=next(x.strip()[6:] for x in block.splitlines() if x.strip().startswith('axon: '));text=json.loads(line);out=[];i=0;quoted=False;escaped=False
 while i<len(text):
  ch=text[i]
  if quoted:
   out.append(ch)
   if escaped:escaped=False
   elif ch=='\\':escaped=True
   elif ch=='"':quoted=False
   i+=1
  elif ch=='"':quoted=True;out.append(ch);i+=1
  elif text.startswith('na()',i):out.append('null');i+=4
  else:out.append(ch);i+=1
 return json.loads(''.join(out).replace('\\$','$'))
changes=[]
for name in changed:
 x,y=constant(a[name]),constant(b[name]);identity=y['id'];card=S/f'rules/apar/{identity.removeprefix("apar.")}/card.yaml';assert y==json.loads(card.read_bytes());before=x['implementations']['axon'];after=y['implementations']['axon'];assert {k for k in before if before[k]!=after[k]}=={'status','path','notes'};x['implementations']['axon']=after;assert x==y;changes.append({'function':name,'ruleId':identity,'delta':['/implementations/axon/path','/implementations/axon/status','/implementations/axon/notes']})
(O/'funcs-metadata-delta.json').write_text(json.dumps({'rootSha256':H((ROOT/rel).read_bytes()),'actualUsedSha256':H((S/rel).read_bytes()),'totalFunctions':len(a),'changedMetadataConstants':changes,'allOtherFunctionsAndOutsideBytesExact':True,'generatorCommand':['/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/bin/python','packages/axon/harness/generate_lib.py'],'commandCwd':'frozen source copy; Root may run same canonical generator after its regression terminates','newNativeLibraryRequired':False},indent=2)+'\n')
# Observe the exact final digest update stream, blocking all subprocesses.
real=hashlib.sha256
class Hash:
 def __init__(self):self.h=real();self.n=0;self.records=[];self.path=None;self.valid=True
 def update(self,value):
  self.h.update(value);step=self.n%4;self.n+=1
  if step==0:
   try:self.path=value.decode()
   except UnicodeError:self.valid=False
  elif step in [1,3]:self.valid &= value==b'\0'
  else:self.records.append({'path':self.path,'bytes':len(value),'sha256':real(value).hexdigest()})
 def __getattr__(self,k):return getattr(self.h,k)
def trace(root):
 hashes=[]
 def factory(*args,**kwargs):
  if args or kwargs:return real(*args,**kwargs)
  h=Hash();hashes.append(h);return h
 with patch('subprocess.Popen',side_effect=AssertionError('No external execution allowed')):
  m=runpy.run_path(str(root/'conformance/provenance.py'))
  with patch('hashlib.sha256',factory):digest=m['corpus_digest'](root,'axon')
 choices=[h for h in hashes if h.hexdigest()==digest];assert len(choices)==1;h=choices[0];assert h.valid and h.n==4*len(h.records);return digest,{r['path']:r for r in h.records}
r,rm=trace(ROOT);c,cm=trace(S);assert rm.keys()==cm.keys() and len(rm)==15045;diff=[p for p in rm if rm[p]!=cm[p]];assert diff==[rel]
(O/'root-inputs-before-sync.json').write_text(json.dumps({'digest':r,'inputs':rm},indent=2)+'\n');(O/'closed-inputs.json').write_text(json.dumps({'digest':c,'inputs':cm},indent=2)+'\n')
(O/'closure-ready.json').write_text(json.dumps({'sourceBase':HEAD,'actualUsedLibrarySha256':art['lib/xeto/aceiot.oba.xetolib']['sha256'],'allFiveUsedArtifactPinsUnchanged':True,'newMetadataInputs':98,'allInputPaths':15045,'pathSetsEqualRoot':True,'remainingByteDifference':diff,'rootPreSyncDigest':r,'closedContextDigest':c,'runAuthorized':False,'scope':'metadata preparation only; first sparse report/body context untouched; no restamp/replay'},indent=2)+'\n');print('closed context ready:98 frozen Git blobs,15045 exact paths,only28 declared metadata constants differ; no actual run')
