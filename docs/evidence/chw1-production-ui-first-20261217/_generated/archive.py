from pathlib import Path
import hashlib,io,json,os,shutil,stat,tarfile
P=Path('/tmp/oba-chw-workspace-browser-first-20261217');O=Path(__file__).resolve().parent
assert shutil.disk_usage(O).free>=3*1024**3
members={};excluded=[]
for d,dirs,files in os.walk(P,followlinks=False):
 base=Path(d);keep=[]
 for n in sorted(dirs):
  q=base/n
  if q.is_symlink():excluded.append({'path':q.relative_to(P).as_posix(),'reason':'shared dependency symlink','target':os.readlink(q)})
  else:keep.append(n)
 dirs[:]=keep
 for n in sorted(files):
  q=base/n;rel=q.relative_to(P).as_posix()
  if q.parent==P and n.startswith('server-') and n.endswith('.log') and not n.endswith('-frozen.log'):
   excluded.append({'path':rel,'reason':'active server log; closed final observed snapshot retained as -frozen.log'});continue
  assert not q.is_symlink() and q.is_file() and not rel.startswith('/') and '..' not in Path(rel).parts
  b=q.read_bytes();members['proof/'+rel]={'file':str(q),'bytes':len(b),'mode':stat.S_IMODE(q.stat().st_mode),'sha256':hashlib.sha256(b).hexdigest()}
q=Path(__file__);b=q.read_bytes();members['archive.py']={'file':str(q),'bytes':len(b),'mode':stat.S_IMODE(q.stat().st_mode),'sha256':hashlib.sha256(b).hexdigest()}
ledger={'format':'oba-proof-members-v1','members':{k:{x:v[x] for x in ['bytes','mode','sha256']} for k,v in sorted(members.items())},'exclusions':excluded};blob=(json.dumps(ledger,indent=2)+'\n').encode();(O/'MANIFEST.json').write_bytes(blob)
archive=O/'chw-workspace-first-proof.tar.gz'
with tarfile.open(archive,'x:gz',compresslevel=6) as t:
 for name,v in sorted(members.items()):
  q=Path(v['file']);b=q.read_bytes();assert len(b)==v['bytes'] and hashlib.sha256(b).hexdigest()==v['sha256'];m=tarfile.TarInfo(name);m.size=len(b);m.mode=v['mode'];m.mtime=int(q.stat().st_mtime);t.addfile(m,io.BytesIO(b))
 m=tarfile.TarInfo('MANIFEST.json');m.size=len(blob);m.mode=0o644;t.addfile(m,io.BytesIO(blob))
seen=set()
with tarfile.open(archive,'r:gz') as t:
 for m in t:
  assert m.isfile() and m.name not in seen and not m.name.startswith('/') and '..' not in Path(m.name).parts;seen.add(m.name);b=t.extractfile(m).read()
  if m.name=='MANIFEST.json':assert b==blob;continue
  rec=ledger['members'][m.name];assert len(b)==rec['bytes'] and m.mode==rec['mode'] and hashlib.sha256(b).hexdigest()==rec['sha256']
assert seen==set(members)|{'MANIFEST.json'}
receipt={'archive':str(archive),'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'payloadMembers':len(members),'payloadBytes':sum(r['bytes'] for r in members.values()),'manifestSha256':hashlib.sha256(blob).hexdigest(),'allMembersReread':True,'scope':'12unique functional UI tests; no native rebuild, original66 UI replay, timing or global promotion'};(O/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
