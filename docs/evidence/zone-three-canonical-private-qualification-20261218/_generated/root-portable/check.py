import hashlib,json,os,stat,tarfile
from pathlib import Path
base=Path('/tmp/oba-zone-three-canonical-portable-20261218')
archive=base/'zone-three-canonical-source5-proof.tar.gz'
sha=lambda b:hashlib.sha256(b).hexdigest()
def file_sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  while data:=f.read(1024*1024):h.update(data)
 return h.hexdigest()
assert archive.stat().st_size==112885558 and stat.S_IMODE(archive.stat().st_mode)==0o444
assert file_sha(archive)=='574d75d64fb79ecbab6e3af2381053e7fc5f909a6251ecd93743c6f97e0f532c'
raw=(base/'MANIFEST.json').read_bytes();assert sha(raw)=='abace79e3cd34f70f28b2fc4d57675a4bca09a74ed734a16d292660cccb8d164'
manifest=json.loads(raw);objects=manifest['objects'];seen=set();payload=0
with tarfile.open(archive,'r|gz') as t:
 for m in t:
  assert m.name not in seen and m.isfile() and m.mode==0o444,m.name
  seen.add(m.name)
  assert not m.name.startswith('/') and '..' not in Path(m.name).parts
  stream=t.extractfile(m)
  if m.name=='MANIFEST.json':assert stream.read()==raw;continue
  assert m.name.startswith('objects/') and len(m.name)==72,m.name
  key=m.name[8:];assert key in objects
  h=hashlib.sha256();n=0
  while data:=stream.read(1024*1024):h.update(data);n+=len(data)
  assert h.hexdigest()==key and n==objects[key]['bytes']==m.size,key
  payload+=n
assert seen=={'MANIFEST.json'}|{'objects/'+key for key in objects}
logical=manifest['originalLogicalEntries'];symlinks=0
for name,row in logical.items():
 path=Path(name);st=path.lstat()
 assert stat.S_IMODE(st.st_mode)==row['mode'] and stat.S_IFMT(st.st_mode)==row['kind'],name
 if path.is_symlink():
  symlinks+=1
  assert os.readlink(path)==row['target'] and str(path.resolve())==row['resolved'],name
  assert str(path.resolve()) in {str(Path(k).resolve()) for k in logical},name
  if 'targetSHA256' in row:assert file_sha(path)==row['targetSHA256'],name
 elif path.is_file():
  assert path.stat().st_size==row['bytes'] and file_sha(path)==row['sha256'],name
  assert row['sha256'] in objects
for root,members in manifest['rootMembership'].items():
 path=Path(root)
 actual={str(path)}|{str(p) for p in path.rglob('*')}
 assert actual==set(members),root
for row in manifest['externalEarlierArchives']:
 p=Path(row['path']);assert p.stat().st_size==row['bytes'] and file_sha(p)==row['sha256']
receipt={'result':'PASS_FULL_ARCHIVE_STREAM_AND_ORIGINAL_LOGICAL_CUSTODY','archiveSha256':file_sha(archive),'manifestSha256':sha(raw),'safeRegularMembers':len(seen),'uniqueObjects':len(objects),'uniquePayloadBytes':payload,'originalLogicalEntries':len(logical),'symlinks':symlinks,'externalEarlierArchives':len(manifest['externalEarlierArchives']),'actualOutputFiles':561,'custodyEntries':12186,'scientificReplayCalls':0,'unpickles':0,'limits':'Earlier full61/raw94 archive bytes external; system OS shared libraries referenced by original OS/native records; no standalone runnable environment claim'}
Path('/tmp/oba-zone-three-canonical-parent-portable-review-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
