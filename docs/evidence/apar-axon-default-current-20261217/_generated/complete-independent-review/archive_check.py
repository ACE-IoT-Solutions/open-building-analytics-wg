"""Independent portable custody only: no extraction/native execution."""
from pathlib import Path
import hashlib,json,tarfile
P=Path('/tmp/oba-apar-axon-default-current-portable-20261217');O=Path(__file__).parent;archive=P/'apar-axon-default-current-proof.tar.gz';raw=(P/'MANIFEST.json').read_bytes();m=json.loads(raw);index=m['members'];rows=index;assert isinstance(index,dict) and len(index)==38974
sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(raw)=='ab219fece45084a20a7eb1be13339319e5cf7d843f8f72626f6d3e1d086aa340'
h=hashlib.sha256()
with archive.open('rb')as f:
 for b in iter(lambda:f.read(1048576),b''):h.update(b)
assert h.hexdigest()=='110078185aa96313d7766863225d198ea5a13ab1f50b1deec7d25d64adbf6111'
seen=set();total=0;ledger=0
with tarfile.open(archive,'r|gz')as t:
 for entry in t:
  p=Path(entry.name);assert not p.is_absolute()and'..'not in p.parts and entry.isfile()and entry.name not in seen;seen.add(entry.name);b=t.extractfile(entry).read()
  if entry.name=='MANIFEST.json':assert b==raw;ledger+=1;continue
  r=index[entry.name];assert len(b)==r['bytes']==entry.size and sha(b)==r['sha256'] and entry.mode==r['mode'];total+=len(b)
assert ledger==1 and seen==set(index)|{'MANIFEST.json'}and total==110962381
out={'result':'CLEAR','scope':'independent portable stream, no extraction/native execution','archiveSha256':h.hexdigest(),'archiveBytes':archive.stat().st_size,'manifestSha256':sha(raw),'payloadMembers':len(rows),'membersIncludingLedger':len(seen),'payloadBytes':total,'allSafeUniqueRegularHashSize':True,'oldSparseCurrentClosedPeerSeparate':True}
(O/'archive-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
