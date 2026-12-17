from pathlib import Path,PurePosixPath
import hashlib,json,tarfile
B=Path('/tmp/oba-r-s6-public-proof-20261217');O=Path('/tmp/oba-r-s6-public-independent-review-20261217');A=Path('/tmp/oba-r-s6-public-package-proof-20261217.tar.gz')
sha=lambda b:hashlib.sha256(b).hexdigest();blob=(B/'MANIFEST.json').read_bytes();expected=json.loads(blob)
assert len(expected)==5391 and A.stat().st_size==6327258 and sha(A.read_bytes())=='82ccdbf3807273d4a739d80446686d22937b74ab0460107a80ac046a1ef3f328'
seen=set();size=0
with tarfile.open(A,'r|gz')as tar:
 for member in tar:
  p=PurePosixPath(member.name);assert member.isreg()and not p.is_absolute()and '..'not in p.parts and member.name not in seen;seen.add(member.name);body=tar.extractfile(member).read()
  if member.name=='MANIFEST.json':assert body==blob;continue
  pin=expected[member.name];assert len(body)==member.size==pin['bytes']and sha(body)==pin['sha256'];size+=len(body)
  assert(B/member.name).is_file()and(B/member.name).read_bytes()==body,member.name
assert seen==set(expected)|{'MANIFEST.json'}and size==19904431
scope=json.loads((B/'SCOPE.json').read_bytes())
r={'decision':'PUBLIC8c32 BOUNDED ARCHIVE STREAM CLEAR','archiveSha256':sha(A.read_bytes()),'manifestSha256':sha(blob),'archiveBytes':A.stat().st_size,'payloadMembers':5391,'payloadBytes':size,'allSafeUniqueRegularSizeHashExact':True,'embeddedLedgerExact':True,'allPhysicalProofMembersByteExact':True,'scope':scope,'limits':['R4.6.2 publicAPI qualification only; prior private4.5.3 proof does not establish new public route on4.5.3.','Separate actual normal79 run is pending and outside sealed archive; no currentness/global admission claim here.','Typed dataframe/semantic6cardfixture/source/firstfailures retained; raw JSON/CSV/NUL/S3 ownership work remains next.','No extraction/backend/R/evaluator/replay by independent reviewer.']}
(O/'archive-receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
