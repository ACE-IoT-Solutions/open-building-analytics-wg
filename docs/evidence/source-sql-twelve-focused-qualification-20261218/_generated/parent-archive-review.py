from pathlib import Path,PurePosixPath
import json,hashlib,tarfile
b=Path('/tmp/oba-source-sql-twelve-focused-portable-20261218')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
archive=b/'source-sql-twelve-focused-proof.tar.gz';manifest=b/'MANIFEST.json';paths=b/'PATHS.json'
assert sha(archive)=='ff647b32430c2b07400e3fdb48a3a9099e770d6afbb06d227bc83c3a4109f75c'
assert sha(manifest)=='7529e2cc10a4d229a97a6482367c04528060fbb4efbf11d97374cb75084038e7'
assert sha(paths)=='2d2b919d9f9e65ed156bdd72f973689fe2f71c7ad8d5a64d7ec1ebb0b1676a44'
index=json.loads(manifest.read_bytes());objects=index['objects'];assert len(objects)==19092
seen=set();size=0
with tarfile.open(archive,'r|gz') as t:
 for m in t:
  p=PurePosixPath(m.name);assert m.isfile() and not p.is_absolute() and '..' not in p.parts and m.name not in seen and m.mode==0o644,m.name
  seen.add(m.name);h=hashlib.sha256();n=0;f=t.extractfile(m)
  while True:
   chunk=f.read(1048576)
   if not chunk:break
   h.update(chunk);n+=len(chunk)
  if m.name=='MANIFEST.json':assert h.hexdigest()==sha(manifest) and n==manifest.stat().st_size
  elif m.name=='PATHS.json':assert h.hexdigest()==sha(paths) and n==paths.stat().st_size
  else:
   r=objects[m.name];assert m.name=='objects/'+r['sha256'] and (h.hexdigest(),n)==(r['sha256'],r['bytes']);size+=n
assert seen==set(objects)|{'PATHS.json','MANIFEST.json'} and size==448737093
mapping=json.loads(paths.read_bytes());entries=mapping['logicalEntries'];assert len(entries)==269295
physical={};logical_bytes=0
for name,r in entries.items():
 p=PurePosixPath(name);assert not p.is_absolute() and '..' not in p.parts
 assert objects['objects/'+r['sha256']]=={'bytes':r['bytes'],'sha256':r['sha256']}
 logical_bytes+=r['bytes'];source=r['physicalSource']
 if source in physical:assert physical[source]==r['sha256']
 else:
  f=Path(source);assert f.stat().st_size==r['bytes'] and sha(f)==r['sha256'],source;physical[source]=r['sha256']
assert logical_bytes==2071811800
receipt={'scope':'Independent complete archive/object/path-map and selected current physical-source verification; no numerical/Source/candidate calls','archiveSha256':sha(archive),'uniqueObjects':len(objects),'objectBytes':size,'safeRegularArchiveMembers':len(seen),'logicalPaths':len(entries),'logicalBytes':logical_bytes,'uniquePhysicalSourcesRehashed':len(physical),'originalExecutableModeOrRunnableExtractionClaim':False}
Path('/tmp/oba-source-sql-focused-archive-parent-review-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
