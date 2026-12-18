"""Stream sealed saved bytes only; no extraction, producer or native calls."""
import hashlib,json,tarfile
from pathlib import Path

BASE=Path('/tmp/oba-source-sql-twelve-focused-portable-20261218')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def safe(name):
 p=Path(name)
 if p.is_absolute() or any(x in ('.','..') for x in p.parts):raise ValueError('Unsafe archive/logical path')
def main():
 receipt=json.loads((BASE/'receipt.json').read_bytes());manifest_raw=(BASE/'MANIFEST.json').read_bytes();ledger=json.loads(manifest_raw)
 if sha(manifest_raw)!=receipt['manifestSha256']:raise ValueError('External manifest hash')
 archive=Path(receipt['archive']);h=hashlib.sha256()
 with archive.open('rb') as stream:
  for chunk in iter(lambda:stream.read(1048576),b''):h.update(chunk)
 if h.hexdigest()!=receipt['archiveSha256']:raise ValueError('Archive hash')
 expected={**ledger['objects'],'PATHS.json':ledger['PATHS.json'],'MANIFEST.json':{'bytes':len(manifest_raw),'sha256':sha(manifest_raw)}};seen=set();mapping=None
 with tarfile.open(archive,'r|gz') as tar:
  for member in tar:
   safe(member.name)
   if not member.isfile() or member.mode!=0o644 or member.name in seen or member.name not in expected:raise ValueError('Member type/mode/membership')
   seen.add(member.name);pin=expected[member.name];stream=tar.extractfile(member);h=hashlib.sha256();count=0;raw_parts=[]
   for chunk in iter(lambda:stream.read(1048576),b''):
    h.update(chunk);count+=len(chunk)
    if member.name in ('PATHS.json','MANIFEST.json'):raw_parts.append(chunk)
   if count!=pin['bytes'] or h.hexdigest()!=pin['sha256']:raise ValueError('Member hash '+member.name)
   if member.name=='PATHS.json':
    raw=b''.join(raw_parts)
    if raw!=(BASE/'PATHS.json').read_bytes():raise ValueError('External path map differs')
    mapping=json.loads(raw)
   if member.name=='MANIFEST.json' and b''.join(raw_parts)!=manifest_raw:raise ValueError('Embedded manifest differs')
 if seen!=set(expected):raise ValueError('Closed archive membership')
 entries=mapping['logicalEntries'];refs=set();physical=0;logical_bytes=0
 for name,pin in entries.items():
  safe(name);object_name='objects/'+pin['sha256'];refs.add(object_name);logical_bytes+=pin['bytes']
  if ledger['objects'].get(object_name)!={'bytes':pin['bytes'],'sha256':pin['sha256']}:raise ValueError('Path/object mapping')
  raw=Path(pin['physicalSource']).read_bytes()
  if len(raw)!=pin['bytes'] or sha(raw)!=pin['sha256']:raise ValueError('Physical saved input drift '+pin['physicalSource'])
  physical+=1
 if refs!=set(ledger['objects']) or len(entries)!=receipt['logicalPaths'] or logical_bytes!=receipt['logicalBytes']:raise ValueError('Exact mapping/object closure')
 result={'archiveSha256':receipt['archiveSha256'],'regularMembers':len(seen),'uniqueObjects':len(ledger['objects']),'logicalPaths':len(entries),'allPhysicalSavedPathsChecked':physical,'embeddedExternalManifestAndMapExact':True,'safeUniqueClosed':True,'mode':'0644transport only','sourceOracleCalls':0,'candidateCalls':0,'savedOnly':True}
 target=Path('/tmp/oba-src12-seal-author-saved-review.json')
 with target.open('x') as stream:json.dump(result,stream,indent=2);stream.write('\n')
 print(json.dumps(result),flush=True)

if __name__=='__main__':main()
