from pathlib import Path
import hashlib,json,tarfile,shutil,stat
out=Path(__file__).parent;p=Path('/tmp/oba-r-lbnl-vignette-first-20261217')
assert shutil.disk_usage(out).free>=3*1024**3
assert (p/'QUALIFICATION-RECEIPT.json').is_file()
assert 'BOTH corrected installed inline SVG/check complete'in(p/'build-corrected1-first.log').read_text()
files={}
for prefix,root in [('qualification',p)]:
 for f in root.rglob('*'):
  if f.is_dir():continue
  assert f.is_file() and not f.is_symlink(),f
  name=prefix+'/'+f.relative_to(root).as_posix();assert name not in files;files[name]=f
files['portable-build.py']=Path(__file__)
rows=[]
for name,f in sorted(files.items()):rows.append({'path':name,'bytes':f.stat().st_size,'mode':stat.S_IMODE(f.stat().st_mode),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
manifest=json.dumps({'members':rows},indent=2).encode()+b'\n';(out/'MANIFEST.json').write_bytes(manifest)
archive=out/'r-lbnl-vignette-proof.tar.gz'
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
receipt={'archiveSha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'archiveBytes':archive.stat().st_size,'manifestSha256':hashlib.sha256(manifest).hexdigest(),'payloadFiles':len(rows),'payloadBytes':total,'allMembersReread':True,'source':__import__('json').loads((p/'QUALIFICATION-RECEIPT.json').read_bytes())['source'],'scope':'R3.2 documentation/data epoch; native544unchanged; original9assets; no nativeLBNL assessment/reportpromotion/publication','excludes':'Stopped container filesystem/cache/OS excluded; exact contexts/installedlibs/TARs retained; immutable cached Rimage IDs recorded; R12archive040c unchanged external'}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
