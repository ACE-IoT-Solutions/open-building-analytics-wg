from pathlib import Path
import hashlib,json,tarfile,shutil,stat
out=Path(__file__).parent;p=Path('/tmp/oba-r12-qualification-20261217');quality=Path('/tmp/oba-r12-source-quality-first-20261217')
assert shutil.disk_usage(out).free>=3*1024**3
assert (p/'QUALIFICATION-RECEIPT.json').is_file()
assert 'BOTH NORMAL97/3405 and DEFAULT CHECK COMPLETE'in(p/'normal-first.log').read_text()
files={}
for prefix,root in [('qualification',p),('source-quality',quality)]:
 for f in root.rglob('*'):
  if f.is_dir():continue
  assert f.is_file() and not f.is_symlink(),f
  name=prefix+'/'+f.relative_to(root).as_posix();assert name not in files;files[name]=f
files['portable-build.py']=Path(__file__)
rows=[]
for name,f in sorted(files.items()):rows.append({'path':name,'bytes':f.stat().st_size,'mode':stat.S_IMODE(f.stat().st_mode),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
manifest=json.dumps({'members':rows},indent=2).encode()+b'\n';(out/'MANIFEST.json').write_bytes(manifest)
archive=out/'r12-native-private-proof.tar.gz'
with tarfile.open(archive,'w:gz')as t:
 for row in rows:
  f=files[row['path']];assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256'];t.add(f,arcname=row['path'],recursive=False)
 t.add(out/'MANIFEST.json',arcname='MANIFEST.json',recursive=False)
seen=set();expected={r['path']:r for r in rows};total=0
with tarfile.open(archive,'r|gz')as t:
 for m in t:
  assert m.isfile() and m.name not in seen and not m.name.startswith('/')and '..'not in Path(m.name).parts;seen.add(m.name);b=t.extractfile(m).read()
  if m.name=='MANIFEST.json':assert b==manifest;continue
  r=expected[m.name];assert len(b)==r['bytes']and m.mode==r['mode']and hashlib.sha256(b).hexdigest()==r['sha256'];total+=len(b)
assert seen==expected.keys()|{'MANIFEST.json'}
receipt={'archiveSha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'archiveBytes':archive.stat().st_size,'manifestSha256':hashlib.sha256(manifest).hexdigest(),'payloadFiles':len(rows),'payloadBytes':total,'allMembersReread':True,'source':'64284f4a0e5ee040e5bda4160459ae1a81eeeada','scope':'Private R12 dual-runtime proof; canonical12NIM; no global admission, report promotion or performance claim','excludes':'Owned stopped container filesystem/cache/OS except retained usedR/libR+installedlibs; source contexts and exact inputs complete for declared R collector'}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
