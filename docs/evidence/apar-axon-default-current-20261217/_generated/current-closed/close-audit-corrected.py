from pathlib import Path
import hashlib,json,re,runpy,sys,subprocess,shutil
from unittest.mock import patch
O=Path(__file__).resolve().parent;S=O/'source';FIRST=Path('/tmp/oba-apar-axon-default-current-first-20261217');ROOT=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216').resolve();HEAD='140fb2ce8cf627c36282aa4404be119e1e1e76c4';H=lambda b:hashlib.sha256(b).hexdigest();rel='packages/axon/src/xeto/aceiot.oba/funcs.xeto';art=json.loads((FIRST/'actual-build-artifacts.json').read_bytes())
for name,pin in art.items():assert H((S/'packages/axon'/name).read_bytes())==pin['sha256']
old=(ROOT/rel).read_text();new=(S/rel).read_text();pattern=re.compile(r'(?ms)^  ([A-Za-z][A-Za-z0-9]*): Func <\n.*?^  > \{[^\n]*\}')
a=list(pattern.finditer(old));b=list(pattern.finditer(new));oldnames=[m[1] for m in a];newnames=[m[1] for m in b];assert newnames[:len(a)]==oldnames and len(set(newnames))==len(newnames);assert all(x[0]==y[0] for x,y in zip(a,b));assert old[:a[0].start()]==new[:b[0].start()] and old[a[-1].end():]==new[b[-1].end():]
for i in range(len(a)-1):assert old[a[i].end():a[i+1].start()]==new[b[i].end():b[i+1].start()]
added=b[len(a):];assert added and all(m[1].startswith('obaApar') for m in added)
sys.path.insert(0,str(S))
with patch('subprocess.Popen',side_effect=AssertionError('No external execution allowed')):
 from packages.axon.harness.apar_metadata import declarations
 expected=declarations(S)
assert len(expected)==len(added) and all(m[0]==value for m,value in zip(added,expected))
(O/'funcs-metadata-delta.json').write_text(json.dumps({'rootSha256':H((ROOT/rel).read_bytes()),'actualUsedSha256':H((S/rel).read_bytes()),'oldFunctions':len(a),'newFunctions':len(b),'appendedAPARFunctions':len(added),'allExistingFunctionsHeaderFooterAndGapsExact':True,'appendedBlocksExactReviewedMetadataAndHandwrittenBodyDeclarations':True,'generatorCommand':['/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/bin/python','packages/axon/harness/generate_lib.py'],'generatorCwd':'frozen Root source after its regression terminates','nativeRebuildRequired':False,'firstAuditSetup':'prepare-closed.py incorrectly assumed same function set; original assertion/log preserved'},indent=2)+'\n')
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
(O/'closure-ready.json').write_text(json.dumps({'sourceBase':HEAD,'actualUsedLibrarySha256':art['lib/xeto/aceiot.oba.xetolib']['sha256'],'allFiveUsedArtifactPinsUnchanged':True,'newMetadataInputs':98,'allInputPaths':15045,'pathSetsEqualRoot':True,'remainingByteDifference':diff,'rootPreSyncDigest':r,'closedContextDigest':c,'runAuthorized':False,'scope':'metadata preparation only; first sparse report/body context untouched; no restamp/replay'},indent=2)+'\n');print('closed context ready:98 frozen Git blobs,15045 exact paths,only deterministic pre-APAR generated source refresh differs; no actual run')
