"""Pack immutable author evidence; independent streamed regular-member reread."""
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile

OUT=Path('/tmp/oba-aircx-r-default-admission-portable-20261217')
roots={'default-admission':Path('/tmp/oba-aircx-r-default-admission-20261217')}
def sha(body):return hashlib.sha256(body).hexdigest()
files=[]
for prefix,root in roots.items():
 for path in sorted(root.rglob('*')):
  if '__pycache__' in path.parts:continue
  assert not path.is_symlink(),path
  if path.is_file():
   name=prefix+'/'+str(path.relative_to(root))
   assert '..' not in PurePosixPath(name).parts
   files.append((name,path))
assert len({name for name,_ in files})==len(files)
ledger=[]
for name,path in files:
 body=path.read_bytes();ledger.append({'path':name,'bytes':len(body),'sha256':sha(body)})
ledgerbody=(json.dumps(ledger,indent=2)+'\n').encode()
(OUT/'MANIFEST.json').write_bytes(ledgerbody)
archive=OUT/'aircx-r-default-admission.tar.gz'
assert not archive.exists()
with tarfile.open(archive,'w:gz',compresslevel=1) as tf:
 for (name,path),row in zip(files,ledger,strict=True):
  body=path.read_bytes();assert len(body)==row['bytes'] and sha(body)==row['sha256'],name
  item=tarfile.TarInfo(name);item.size=len(body);item.mode=0o644
  tf.addfile(item,io.BytesIO(body))
 item=tarfile.TarInfo('MANIFEST.json');item.size=len(ledgerbody);item.mode=0o644
 tf.addfile(item,io.BytesIO(ledgerbody))
expected={r['path']:r for r in ledger};seen=set();total=0
with tarfile.open(archive,'r:gz') as tf:
 for item in tf:
  assert item.isfile() and item.name not in seen and not item.name.startswith('/')
  assert '..' not in PurePosixPath(item.name).parts
  seen.add(item.name);body=tf.extractfile(item).read()
  if item.name=='MANIFEST.json':assert body==ledgerbody
  else:
   row=expected[item.name];assert len(body)==row['bytes'] and sha(body)==row['sha256'],item.name
   total+=len(body)
assert seen==set(expected)|{'MANIFEST.json'}
receipt={'archive':archive.name,'bytes':archive.stat().st_size,'sha256':sha(archive.read_bytes()),
 'manifestSha256':sha(ledgerbody),'regularPayloadMembers':len(ledger),'regularMembersIncludingLedger':len(seen),
 'payloadBytesExcludingLedger':total,'streamedSafeUniqueSizeHashVerified':True,
 'source':'140fb2ce8cf627c36282aa4404be119e1e1e76c4',
 'scope':'actual admitted DEFAULT both-runtime quality +ordinary79/2296 each; no overlay/no454typed replay; saved verifier first newline failure preserved'}
(OUT/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
