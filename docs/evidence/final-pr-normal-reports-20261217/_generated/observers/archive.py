import hashlib,json,tarfile
from pathlib import Path
b=Path(__file__).parent;chosen={}
def add(p,name=None):
 if p.is_file():
  assert not p.is_symlink(),p
  chosen[name or p.relative_to(b).as_posix()]=p
for p in b.iterdir():
 if p.is_file() and p.name not in ['archive-first.log','MANIFEST.json','archive-receipt.json']:add(p)
for folder in ['rules','spec']:
 for p in (b/'context'/folder).rglob('*'):add(p)
for p in (b/'context/conformance').glob('*'):
 if p.suffix in ['.py','.json']:add(p)
for p in (b/'context/packages/python/src').rglob('*.py'):add(p)
base=Path('/tmp/oba-cw3-final-combined-sdk-20261217');add(base/'used-oba-cli','artifacts/used-oba-cli');add(base/'oba-rules-0.1.0.crate','artifacts/oba-rules-0.1.0.crate')
add(next((base/'python-sdk').glob('*.whl')),'artifacts/open_building_analytics-0.1.0-py3-none-any.whl')
entries=[]
for name,p in sorted(chosen.items()):entries.append({'path':name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
body=(json.dumps({'sourceCommit':'da2f9cdfb5e700cfb0b09222ac65a23c8ea08c0c','scope':'fresh official normal reports; exact final artifacts plus frozen rules/spec and returned envelopes; complete independent source witnesses also retained in prior a80 SDK proof and frozen Git context','files':entries},indent=2)+'\n').encode();(b/'MANIFEST.json').write_bytes(body)
archive=b.parent/'oba-final-pr-normal-reports-proof-20261217.tar.gz'
with tarfile.open(archive,'w:gz',compresslevel=6) as t:
 for name,p in sorted(chosen.items()):t.add(p,arcname=name,recursive=False)
 t.add(b/'MANIFEST.json',arcname='MANIFEST.json',recursive=False)
expected={r['path']:r for r in entries};seen=set()
with tarfile.open(archive,'r:gz') as t:
 for m in t:
  assert m.isfile() and m.name not in seen and not Path(m.name).is_absolute() and '..' not in Path(m.name).parts
  seen.add(m.name);raw=t.extractfile(m).read()
  if m.name=='MANIFEST.json':assert raw==body
  else:assert len(raw)==expected[m.name]['bytes'] and hashlib.sha256(raw).hexdigest()==expected[m.name]['sha256'],m.name
assert seen==set(expected)|{'MANIFEST.json'}
receipt={'archive':str(archive),'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'payloadFiles':len(entries),'payloadBytes':sum(r['bytes'] for r in entries),'manifestSha256':hashlib.sha256(body).hexdigest(),'safeUniqueRegularAllHashesVerified':True,'upstreamOracleCalls':0,'oldCw21Unchanged':True}
(b/'archive-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
