"""Stream sealed archive closure, no extraction or evaluation."""
from pathlib import Path,PurePosixPath
import tarfile,json,hashlib
P=Path('/tmp/oba-r-s6-wire-current-proof-20261217')
A=Path('/tmp/oba-r-s6-wire-current-proof-20261217.tar.gz')
O=Path('/tmp/oba-r-s6-wire-current-independent-review-20261217')
raw=(P/'MANIFEST.json').read_bytes();ledger=json.loads(raw)
def sha(body):return hashlib.sha256(body).hexdigest()
h=hashlib.sha256()
with A.open('rb') as s:
 for block in iter(lambda:s.read(1024*1024),b''):h.update(block)
assert h.hexdigest()=='63c4e268f4f216550f000b260979a420b5dbd94d758836cf7b12c7bef92c79b3'
assert A.stat().st_size==20145146
seen=set();payload=set();total=0;embedded=False
with tarfile.open(A,'r|gz') as archive:
 for m in archive:
  path=PurePosixPath(m.name)
  assert not path.is_absolute() and '..' not in path.parts and path.as_posix()==m.name
  assert '\\' not in m.name and m.name not in seen and m.isfile(),m.name
  seen.add(m.name);body=archive.extractfile(m).read();assert len(body)==m.size
  if m.name=='MANIFEST.json':assert body==raw;embedded=True;continue
  assert m.name in ledger,m.name
  pin=ledger[m.name];assert m.size==pin['bytes'] and sha(body)==pin['sha256'],m.name
  payload.add(m.name);total+=len(body)
assert embedded and payload==set(ledger) and len(payload)==42985
assert total==sum(r['bytes'] for r in ledger.values())==106563546
result={'decision':'INDEPENDENT STREAM CLOSURE PASS','archiveSha256':h.hexdigest(),'archiveBytes':A.stat().st_size,'manifestSha256':sha(raw),'payloadMembers':len(payload),'regularMembersIncludingLedger':len(seen),'payloadBytes':total,'exactSafeUniqueRegularMembers':True,'embeddedLedgerByteExact':True,'limits':['No extraction, R, backend, evaluator or replay.','Closure readback supports existing saved review scopes; no new admission or runtime credit.']}
(O/'archive-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
