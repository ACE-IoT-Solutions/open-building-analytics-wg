"""Single portable original-source proof, immutable manifest and stream verification."""
from pathlib import Path,PurePosixPath
import hashlib
import io
import json
import os
import posixpath
import tarfile

ROOT=Path('/tmp/oba-openfdd-sensor-reference-first-20261217')
OUT=Path(__file__).parent
ARCHIVE=OUT/'sensor-sweeps-original-reference.tar.gz'
assert not ARCHIVE.exists()
sha=lambda b:hashlib.sha256(b).hexdigest()
members={};excluded=[]
for p in sorted(ROOT.rglob('*')):
 rel=p.relative_to(ROOT).as_posix()
 if 'postgres-data'in p.relative_to(ROOT).parts or '__pycache__'in p.parts:
  if p.is_file()or p.is_symlink():excluded.append(rel)
  continue
 if p.is_symlink():
  assert rel in ['source/open_fdd/data/openfdd-roles.json','source-closure-corrected1/open_fdd/data/openfdd-roles.json']
  target=p.readlink().as_posix();assert target=='../../roles/openfdd-roles.json'
  resolved=posixpath.normpath(posixpath.join(posixpath.dirname(rel),target))
  assert not resolved.startswith('../') and (ROOT/resolved).is_file()
  raw=target.encode();members[rel]=dict(type='symlink',target=target,bytes=len(raw),sha256=sha(raw),mode=p.lstat().st_mode&0o777)
 elif p.is_file():
  raw=p.read_bytes();members[rel]=dict(type='regular',bytes=len(raw),sha256=sha(raw),mode=p.stat().st_mode&0o777)
manifest=(json.dumps(dict(formatVersion=1,scope='Original source/hand proof, not native candidate admission',members=members,excludedPolicy='Owned stopped raw database and disposable __pycache__ only',excludedCount=len(excluded)),indent=2)+'\n').encode()
(OUT/'MANIFEST.json').write_bytes(manifest)
with tarfile.open(ARCHIVE,'w:gz',compresslevel=6)as tar:
 for rel,row in members.items():
  tar.add(ROOT/rel,arcname=rel,recursive=False)
 info=tarfile.TarInfo('MANIFEST.json');info.size=len(manifest);info.mode=0o644
 tar.addfile(info,io.BytesIO(manifest))
seen=set();payload_bytes=0
with tarfile.open(ARCHIVE,'r:gz')as tar:
 for item in tar:
  assert item.name not in seen and not PurePosixPath(item.name).is_absolute()and'..'not in PurePosixPath(item.name).parts
  seen.add(item.name)
  if item.name=='MANIFEST.json':assert tar.extractfile(item).read()==manifest;continue
  row=members[item.name]
  assert item.mode==row['mode']
  if row['type']=='symlink':assert item.issym()and item.linkname==row['target']
  else:
   assert item.isfile()and item.size==row['bytes']
   raw=tar.extractfile(item).read();assert sha(raw)==row['sha256'];payload_bytes+=len(raw)
 assert seen==set(members)|{'MANIFEST.json'}
receipt=dict(archive=str(ARCHIVE),sha256=sha(ARCHIVE.read_bytes()),bytes=ARCHIVE.stat().st_size,manifestSha256=sha(manifest),payloadMembers=len(members),regular=sum(r['type']=='regular'for r in members.values()),safeOriginalSymlinks=2,payloadRegularBytes=payload_bytes,allMembersStreamVerified=True,sourceCallsDuringArchive=0)
(OUT/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
