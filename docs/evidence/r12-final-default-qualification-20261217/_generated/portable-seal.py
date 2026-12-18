from pathlib import Path
import hashlib,json,tarfile,shutil
S=Path('/tmp/oba-r12-final-default-qualification-20261217');O=Path(__file__).parent;assert shutil.disk_usage(O).free>=3*1024**3
assert json.loads((S/'QUALIFICATION-RECEIPT.json').read_bytes())['ownedContainersStopped']
files=sorted(f for f in S.rglob('*')if f.is_file()and '__pycache__'not in f.parts);ledger={}
for f in files:
 assert not f.is_symlink();rel=str(f.relative_to(S));b=f.read_bytes();ledger[rel]={'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'mode':f.stat().st_mode&0o777}
raw=(json.dumps(ledger,indent=2)+'\n').encode();(O/'MANIFEST.json').write_bytes(raw)
a=O/'r12-final-default-proof.tar.gz';assert not a.exists()
with tarfile.open(a,'w:gz')as t:
 for f in files:t.add(f,arcname=str(f.relative_to(S)),recursive=False)
 t.add(O/'MANIFEST.json',arcname='MANIFEST.json',recursive=False)
seen=set()
with tarfile.open(a)as t:
 for m in t:
  assert m.isfile()and m.name not in seen and not m.name.startswith('/')and '..'not in Path(m.name).parts;seen.add(m.name);b=t.extractfile(m).read()
  if m.name=='MANIFEST.json':assert b==raw
  else:
   v=ledger[m.name];assert len(b)==v['bytes']and hashlib.sha256(b).hexdigest()==v['sha256']and(m.mode&0o777)==v['mode']
assert seen==set(ledger)|{'MANIFEST.json'}
r={'archiveSha256':hashlib.sha256(a.read_bytes()).hexdigest(),'archiveBytes':a.stat().st_size,'payloadMembers':len(ledger),'payloadBytes':sum(v['bytes']for v in ledger.values()),'ledgerSha256':hashlib.sha256(raw).hexdigest(),'allMemberReadback':'PASS','safeUniqueRegular':True}
(O/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
