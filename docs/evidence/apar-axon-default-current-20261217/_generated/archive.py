from pathlib import Path
import hashlib,io,json,os,shutil,stat,tarfile
O=Path(__file__).resolve().parent
P=Path('/tmp/oba-apar-axon-default-current-first-20261217')
assert shutil.disk_usage(O).free>=3*1024**3
sources={'first-sparse':P,'current-closed':Path('/tmp/oba-apar-axon-default-current-closed-20261217'),'peer':Path('/tmp/oba-apar-axon-default-current-independent-review-20261217')}
excluded=[];members={}
# pytest-created copies/caches are disposable; first logs/XML, prepared sources, actual used libraries and generated outputs remain.
skip_top={'pytest-tmp','pytest-cache'}
for prefix,root in sources.items():
 for current,dirs,files in os.walk(root,followlinks=False):
  d=Path(current); rel=d.relative_to(root)
  keep=[]
  for name in sorted(dirs):
   q=d/name
   if name in {'__pycache__','.pytest_cache'} or (not rel.parts and name in skip_top) or q.is_symlink():
    excluded.append({'path':prefix+'/'+str(q.relative_to(root)),'reason':'disposable pytest context/cache or symlink; no source/proof body exclusion'})
   else:keep.append(name)
  dirs[:]=keep
  for name in sorted(files):
   q=d/name;a=prefix+'/'+q.relative_to(root).as_posix()
   if q.is_symlink():
    excluded.append({'path':a,'reason':'symlink not archived','target':os.readlink(q)});continue
   assert q.is_file() and not a.startswith('/') and '..' not in Path(a).parts
   raw=q.read_bytes();members[a]={'bytes':len(raw),'mode':stat.S_IMODE(q.stat().st_mode),'sha256':hashlib.sha256(raw).hexdigest(),'file':str(q)}
# Retain this actual packing recipe too, without observing a changing finalizer stdout.
q=Path(__file__);raw=q.read_bytes();members['archive.py']={'bytes':len(raw),'mode':stat.S_IMODE(q.stat().st_mode),'sha256':hashlib.sha256(raw).hexdigest(),'file':str(q)}
ledger={'format':'oba-proof-members-v1','members':{k:{x:v[x] for x in ['bytes','mode','sha256']} for k,v in sorted(members.items())},'exclusions':excluded}
blob=(json.dumps(ledger,indent=2)+'\n').encode();(O/'MANIFEST.json').write_bytes(blob)
archive=O/'apar-axon-default-current-proof.tar.gz'
with tarfile.open(archive,'x:gz',compresslevel=6) as t:
 for name,v in sorted(members.items()):
  q=Path(v['file']);raw=q.read_bytes();assert len(raw)==v['bytes'] and hashlib.sha256(raw).hexdigest()==v['sha256']
  info=tarfile.TarInfo(name);info.size=len(raw);info.mode=v['mode'];info.mtime=int(q.stat().st_mtime);t.addfile(info,io.BytesIO(raw))
 info=tarfile.TarInfo('MANIFEST.json');info.size=len(blob);info.mode=0o644;t.addfile(info,io.BytesIO(blob))
seen=set()
with tarfile.open(archive,'r:gz') as t:
 for member in t:
  assert member.isfile() and member.name not in seen and not member.name.startswith('/') and '..' not in Path(member.name).parts
  seen.add(member.name);raw=t.extractfile(member).read()
  if member.name=='MANIFEST.json':assert raw==blob;continue
  meta=ledger['members'][member.name];assert len(raw)==meta['bytes'] and member.mode==meta['mode'] and hashlib.sha256(raw).hexdigest()==meta['sha256']
assert seen==set(members)|{'MANIFEST.json'}
receipt={'archive':str(archive),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'bytes':archive.stat().st_size,'payloadMembers':len(members),'payloadBytes':sum(v['bytes'] for v in members.values()),'manifestSha256':hashlib.sha256(blob).hexdigest(),'allMembersReread':True,'scope':'current closed default59/1769 plus original sparse context; no timing or report restamp'}
(O/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
