from pathlib import Path,PurePosixPath
import hashlib,json,tarfile,collections
B=Path('/tmp/oba-zone-three-raw-portable-20261218');R=Path(__file__).parent
j=lambda p:json.loads(p.read_bytes())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while chunk:=f.read(1048576):h.update(chunk)
 return h.hexdigest()
a=B/'zone-three-raw-component-proof.tar.gz';m=B/'MANIFEST.json'
assert sha(a)=='29512dcdbd9caa1a5b7f57cc960bec98d482176939001b57432e823dea723904' and a.stat().st_size==47615689
assert sha(m)=='4f3a99201600d6a7f8f66fb116247acb7c19164c5b639bf26fd9771094e9a321'
rows=j(m);assert len(rows)==5782 and sum(r['bytes'] for r in rows)==149706231
wanted={r['path']:r for r in rows};assert len(wanted)==len(rows)
seen=set();total=0;paths=None
with tarfile.open(a,'r|gz') as t:
 for member in t:
  name=member.name;p=PurePosixPath(name);assert member.isfile() and member.mode==0o644 and not p.is_absolute() and '..' not in p.parts and name not in seen
  seen.add(name);f=t.extractfile(member);h=hashlib.sha256();size=0;parts=[]
  while chunk:=f.read(1048576):
   h.update(chunk);size+=len(chunk)
   if name=='PATHS.json':parts.append(chunk)
  if name=='MANIFEST.json':assert h.hexdigest()==sha(m) and size==m.stat().st_size
  else:
   row=wanted[name];assert h.hexdigest()==row['sha256'] and size==row['bytes'],name;total+=size
   if name=='PATHS.json':paths=json.loads(b''.join(parts))
assert seen==set(wanted)|{'MANIFEST.json'} and total==149706231 and len(paths)==7596
symlinks=[]
for name,row in paths.items():
 p=PurePosixPath(name);assert not p.is_absolute() and '..' not in p.parts
 object_row=wanted['objects/'+row['sha256']];assert object_row['bytes']==row['bytes']
 source=Path(row['sourcePath']);assert sha(source)==row['sha256'] and source.stat().st_size==row['bytes'],name
 if row['sourceSymlink'] is not None:
  assert source.is_symlink() and str(source.readlink())==row['sourceSymlink'];symlinks.append(name)
ref=j(Path('/tmp/oba-zone-three-native-qualification-plan-20261218/freeze2/RUNTIME.json'))
by_source={r['sourcePath']:r for r in paths.values()}
for row in ref['files']:
 found=by_source[row['path']];assert found['sha256']==row['sha256'] and found['bytes']==row['bytes']
actual=Path('/tmp/oba-zone-three-native-qualification-first-20261218');actual_files=[p for p in actual.rglob('*') if p.is_file()]
for p in actual_files:assert str(p) in by_source
assert len(actual_files)==836
r={'scope':'Independent saved raw-zone94 portable proof full stream and logical/runtime/current-source verification only','archiveSha256':sha(a),'safeUniqueRegularArchiveMembers':5783,'payloadMembers':5782,'payloadBytes':total,'logicalPaths':7596,'currentLogicalPreimagesRehashed':7596,'runtimeFilesIncluded':6503,'actualFilesIncluded':836,'sourceSymlinkDescriptors':len(symlinks),'transportMode': '0644 only; original execution modes retained in runtime inventories, no runnable extraction claim','nativeOrSourceCalls':0,'canonicalAdmission':False}
(R/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
