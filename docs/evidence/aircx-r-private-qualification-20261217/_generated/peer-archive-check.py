"""Stream portable proof without extraction/native execution."""
from pathlib import Path
import hashlib,json,tarfile
P=Path('/tmp/oba-aircx-r-portable-20261217');O=Path(__file__).parent
archive=P/'aircx-r-private-qualification.tar.gz';raw=(P/'MANIFEST.json').read_bytes();rows=json.loads(raw);index={r['path']:r for r in rows};assert len(index)==len(rows)==145572
sha=lambda b:hashlib.sha256(b).hexdigest();h=hashlib.sha256()
with archive.open('rb')as f:
 for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
assert h.hexdigest()=='09ac7cbc829d96cbb4a1971118773d959cfee1f9a572c5580ac7e9e5ade7b082'
assert sha(raw)=='d5e07a024e20cf4dde0b00700ebbdac6c6f351d25bf2f3d75aba59612406777f'
seen=set();payload=0
with tarfile.open(archive,'r|gz')as t:
 for m in t:
  p=Path(m.name);assert not p.is_absolute() and '..'not in p.parts and m.name not in seen and m.isfile();seen.add(m.name)
  b=t.extractfile(m).read();assert len(b)==m.size
  if m.name=='MANIFEST.json':assert b==raw
  else:r=index[m.name];assert len(b)==r['bytes']and sha(b)==r['sha256'];payload+=len(b)
assert seen==set(index)|{'MANIFEST.json'} and payload==458362032
out={'result':'CLEAR','scope':'independent portable archive stream; no extraction or native execution','sha256':h.hexdigest(),'bytes':archive.stat().st_size,'manifestSha256':sha(raw),'payloadMembers':len(index),'membersIncludingLedger':len(seen),'payloadBytes':payload,'allSafeUniqueRegularSizeHash':True}
(O/'archive-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
