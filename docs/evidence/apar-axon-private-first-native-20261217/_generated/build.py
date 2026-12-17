from pathlib import Path, PurePosixPath
import hashlib,io,json,os,shutil,stat,subprocess,tarfile
out=Path(__file__).resolve().parent
primary=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg')
archive=out/'apar-axon-private-proof.tar.gz'
assert not archive.exists()
assert shutil.disk_usage(out).free>=3*1024**3
quality=Path('/tmp/oba-apar-axon-old31-quality-20261217')
assert json.loads((quality/'old31-regression-first-exit.json').read_text())['exit']==0
assert not subprocess.check_output(['git','status','--porcelain'],cwd=primary)
source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=primary,text=True).strip()
assert source_head.startswith('4fb8c1de')
entries={};excluded=[]
def add(name,path=None,data=None,mode=None):
 assert name not in entries
 p=PurePosixPath(name);assert not p.is_absolute() and '..' not in p.parts
 if path is not None:
  if path.is_symlink():
   excluded.append({'path':name,'reason':'pytest convenience symlink; regular target files retained independently','target':os.readlink(path)});return
  assert path.is_file()
  mode=stat.S_IMODE(path.stat().st_mode);payload=path.read_bytes()
 else: payload=data
 entries[name]={'source':path,'data':data,'mode':mode or 0o644,'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest()}
roots=[('native',Path('/tmp/oba-apar-axon-first-native-20261216')),('old31',quality),('independent-review',Path('/tmp/oba-apar-axon-independent-review-20261217')),('source-audit',Path('/tmp/oba-apar-axon-source-audit-20261216'))]
for prefix,root in roots:
 for p in sorted(root.rglob('*')):
  if not (p.is_file() or p.is_symlink()):continue
  rel=p.relative_to(root).as_posix()
  if prefix=='native' and rel=='containers-before.json':
   excluded.append({'path':prefix+'/'+rel,'reason':'Unrelated all-host container observation; task-specific image/runtime receipts retained','sha256':hashlib.sha256(p.read_bytes()).hexdigest()});continue
  add(prefix+'/'+rel,path=p)
# Exact BEFORE-candidate authority, including historical paths not copied into runtime.
original='c42c613d'
ledgers=[]
for p in sorted((primary/'docs/evidence/apar-axon-private-source-20261216/_generated').glob('files-*.json')):
 ledgers+=json.loads(p.read_text())
assert len(ledgers)==1311 and len({r['path'] for r in ledgers})==1311
for row in ledgers:
 data=subprocess.check_output(['git','show',f"{original}:{row['path']}"],cwd=primary)
 assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256'],row['path']
 add('authority-preimages/'+row['path'],data=data)
# Current committed transport/core/design distinct from executed4bd FIRST351 snapshot.
paths=subprocess.check_output(['git','ls-tree','-r','--name-only',source_head,'packages/axon','docs/evidence/apar-axon-private-source-20261216','docs/plans/apar-axon-private-20261216.md'],cwd=primary,text=True).splitlines()
for rel in paths:
 add('source-current/'+rel,data=subprocess.check_output(['git','show',f'{source_head}:{rel}'],cwd=primary))
add('tooling/build.py',path=Path(__file__))
scope={'format':'oba-apar-axon-private-portable-proof-v1','sourceHead':source_head,'first351SourceHead':'4bd1f8a6','originalAuthorityCommit':original,'scope':'Private native28/351 plus separate overlapping controls; old31 normal1418 regression; actual28 production Axon APAR NIM','limitations':['Full351 original independent hand owns raw/confirmed/summary; full5-field P/R captures regression only','Year0000 UTC unexecuted/open','Original lazy compiler raw streams and two successful count stderr streams overwritten before UUID repair; never reconstructed','Old31 first72PASS/1FAIL retained, narrow legacy context fix; utility first0/0 input closure failure and two pre-evaluator launcher assertion failures retained','Archive symlink exclusions only convenience aliases; all actual regular files retained'],'exclusions':excluded}
add('SCOPE.json',data=(json.dumps(scope,indent=2)+'\n').encode())
manifest={'formatVersion':1,'files':[{'path':name,**{k:rec[k] for k in ['mode','bytes','sha256']}} for name,rec in sorted(entries.items())]}
manifest_bytes=(json.dumps(manifest,indent=2)+'\n').encode()
(out/'MANIFEST.json').write_bytes(manifest_bytes)
with archive.open('xb') as file:
 with tarfile.open(fileobj=file,mode='w:gz',compresslevel=6) as tar:
  for name,record in sorted(entries.items()):
   payload=record['source'].read_bytes() if record['source'] is not None else record['data']
   assert len(payload)==record['bytes'] and hashlib.sha256(payload).hexdigest()==record['sha256'],name
   info=tarfile.TarInfo(name);info.size=len(payload);info.mode=record['mode'];info.mtime=0
   tar.addfile(info,io.BytesIO(payload))
  info=tarfile.TarInfo('MANIFEST.json');info.size=len(manifest_bytes);info.mode=0o644;tar.addfile(info,io.BytesIO(manifest_bytes))
# Full independent reread of compressed payload, not extraction.
seen=set();lookup={r['path']:r for r in manifest['files']}
with tarfile.open(archive,'r:gz') as tar:
 for member in tar:
  assert member.isfile() and member.name not in seen;seen.add(member.name)
  data=tar.extractfile(member).read()
  if member.name=='MANIFEST.json':assert data==manifest_bytes;continue
  pin=lookup[member.name]
  assert len(data)==pin['bytes'] and hashlib.sha256(data).hexdigest()==pin['sha256'] and member.mode==pin['mode']
assert seen==set(lookup)|{'MANIFEST.json'}
receipt={'archive':str(archive),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'bytes':archive.stat().st_size,'payloadMembers':len(entries),'payloadBytes':sum(x['bytes'] for x in entries.values()),'manifestSha256':hashlib.sha256(manifest_bytes).hexdigest(),'sourceHead':source_head,'reread':'all regular members sizes/modes/hashes + embedded exact manifest + safe unique paths PASS'}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
