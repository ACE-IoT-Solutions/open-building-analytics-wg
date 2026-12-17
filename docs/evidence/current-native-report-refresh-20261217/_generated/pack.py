from pathlib import Path
import hashlib,json,tarfile,io
BASE=Path(__file__).parent
ROOT=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
sources={}
for directory,prefix in [(Path('/tmp/oba-current-global-cdl-first-20261217'),'cdl'),(BASE/'artifacts','artifacts')]:
 for p in sorted(directory.rglob('*')):
  if p.is_file():
   assert not p.is_symlink();sources[prefix+'/'+p.relative_to(directory).as_posix()]=p
for p in sorted(ROOT.glob('conformance/results/*.json')):sources['normal/'+p.name]=p
for p in sorted(ROOT.glob('conformance/profile-results/*.json')):sources['profiles/'+p.name]=p
for p in sorted(Path('/tmp').glob('oba-current-profile-*-first-20261217-diagnostics.json')):sources['diagnostics/'+p.name]=p
for p in sorted(Path('/tmp').glob('oba-current-*-20261217.log')):
 if p.is_file():sources['logs/'+p.name]=p
for p in sorted(Path('/tmp').glob('oba-current-*-review-20261217.json')):sources['reviews/'+p.name]=p
rows={name:{'bytes':p.stat().st_size,'mode':p.stat().st_mode&0o777,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for name,p in sources.items()}
manifest=(json.dumps({'scope':'Actual source-run outputs/graphs/binaries; not new SDK qualification or workplan completion','files':rows},sort_keys=True,indent=2)+'\n').encode();(BASE/'MANIFEST.json').write_bytes(manifest)
archive=BASE/'current-native-reports-proof.tar.gz';assert not archive.exists()
with tarfile.open(archive,'w:gz',compresslevel=4) as t:
 for name,p in sources.items():t.add(p,arcname=name,recursive=False)
 m=tarfile.TarInfo('MANIFEST.json');m.size=len(manifest);m.mode=0o644;t.addfile(m,io.BytesIO(manifest))
seen=set();total=0
with tarfile.open(archive,'r|gz') as t:
 for m in t:
  p=Path(m.name);assert m.isfile() and not p.is_absolute() and '..' not in p.parts and m.name not in seen;seen.add(m.name);body=t.extractfile(m).read()
  if m.name=='MANIFEST.json':assert body==manifest
  else:
   r=rows[m.name];assert m.size==len(body)==r['bytes'] and m.mode==r['mode'] and hashlib.sha256(body).hexdigest()==r['sha256'];total+=len(body)
assert len(seen)==len(rows)+1
receipt={'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'bytes':archive.stat().st_size,'payloadFiles':len(rows),'payloadBytes':total,'allSafeUniqueModeSizeHashVerified':True,'manifestSha256':hashlib.sha256(manifest).hexdigest()};(BASE/'archive-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
