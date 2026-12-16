from pathlib import Path,PurePosixPath
import hashlib,json,tarfile
P=Path('/tmp/oba-szvav-typed-owner-proof-20261216');O=Path(__file__).parent
rec=json.loads((P/'portable-receipt.json').read_text());ledger=(P/'portable-members.json').read_bytes()
assert hashlib.sha256(ledger).hexdigest()==rec['ledgerSha256']
pins={r['path']:r for r in json.loads(ledger)['files']};assert len(pins)==15214
h=hashlib.sha256();a=Path(rec['archive'])
with a.open('rb') as f:
 while c:=f.read(1048576):h.update(c)
assert a.stat().st_size==rec['archiveBytes'] and h.hexdigest()==rec['archiveSha256']
seen=set();total=0
with tarfile.open(a,'r|gz') as t:
 for member in t:
  path=member.name;assert member.isfile() and path not in seen
  q=PurePosixPath(path);assert not q.is_absolute() and '..' not in q.parts
  f=t.extractfile(member);h=hashlib.sha256();size=0
  while c:=f.read(1048576):size+=len(c);h.update(c)
  assert size==member.size
  if path=='portable-members.json':assert h.hexdigest()==rec['ledgerSha256']
  else:
   pin=pins[path];assert size==pin['bytes'] and h.hexdigest()==pin['sha256'],path
  seen.add(path);total+=size
assert seen==pins.keys()|{'portable-members.json'}
result={'archiveSha256':rec['archiveSha256'],'ledgerSha256':rec['ledgerSha256'],'verifiedUniqueRegularMembers':len(seen),'uncompressedBytesStreamed':total,'extractedFiles':0,'firstMismatch':None}
(O/'archive-results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
