from pathlib import Path,PurePosixPath
import hashlib,json,tarfile,io
BASE=Path(__file__).parent
ROOTS={'rust':Path('/tmp/oba-final-authority-rust-slim-sdk-20261217'),'python':Path('/tmp/oba-final-authority-python-sdk-20261217')}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as s:
  for b in iter(lambda:s.read(1048576),b''):h.update(b)
 return h.hexdigest()
for label,root in ROOTS.items():
 rows=[];omitted=[]
 for p in sorted(root.rglob('*')):
  rel=p.relative_to(root)
  if 'target' in rel.parts or '__pycache__' in rel.parts or p.suffix=='.pyc':continue
  if p.is_symlink():omitted.append({'path':str(rel),'target':str(p.readlink())});continue
  if p.is_file():rows.append({'path':str(rel),'bytes':p.stat().st_size,'sha256':sha(p)})
 manifest={'scope':'Completed qualification evidence; disposable target/bytecode caches omitted. Exact executed Rust unit/SDK/global-consumer binaries separately retained; installed CLI retained. External runtime/toolchain/OS not hermetic. Originals and all caches untouched.','files':rows,'omittedSymlinks':omitted}
 body=(json.dumps(manifest,indent=2)+'\n').encode();(BASE/(label+'-manifest.json')).write_bytes(body)
 dest=BASE/(label+'-proof.tar.gz')
 with tarfile.open(dest,'w:gz',compresslevel=1) as t:
  for r in rows:t.add(root/r['path'],arcname=r['path'],recursive=False)
  info=tarfile.TarInfo('PROOF-MANIFEST.json');info.size=len(body);t.addfile(info,io.BytesIO(body))
 observed=set();index={r['path']:r for r in rows}
 with tarfile.open(dest,'r:gz') as t:
  for m in t:
   assert m.isfile() and m.name not in observed
   assert not PurePosixPath(m.name).is_absolute() and '..' not in PurePosixPath(m.name).parts
   observed.add(m.name);s=t.extractfile(m);h=hashlib.sha256();n=0
   for b in iter(lambda:s.read(1048576),b''):h.update(b);n+=len(b)
   if m.name=='PROOF-MANIFEST.json':assert n==len(body) and h.hexdigest()==hashlib.sha256(body).hexdigest()
   else:assert n==index[m.name]['bytes'] and h.hexdigest()==index[m.name]['sha256']
 assert observed==set(index)|{'PROOF-MANIFEST.json'}
 assert all(sha(root/r['path'])==r['sha256'] for r in rows)
 result={'archive':str(dest),'bytes':dest.stat().st_size,'sha256':sha(dest),'manifestSha256':hashlib.sha256(body).hexdigest(),'payloadFiles':len(rows),'expandedBytes':sum(r['bytes'] for r in rows),'fullyReread':True,'originalsUnchanged':True,'omittedSymlinks':len(omitted)}
 (BASE/(label+'-receipt.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
