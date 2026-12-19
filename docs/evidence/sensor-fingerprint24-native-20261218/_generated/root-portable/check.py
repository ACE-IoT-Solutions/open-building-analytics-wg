import hashlib,json,stat,tarfile
from pathlib import Path
base=Path('/tmp/oba-sensor-fingerprint24-portable-20261218')
sha=lambda b:hashlib.sha256(b).hexdigest()
def fsha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
raw=(base/'MANIFEST.json').read_bytes();assert sha(raw)=='f9ffb8dacb3e0eec34d982f60efeb46ae8fc522c1ce9e41d700ef8316a81b2ad'
d=json.loads(raw);archive=base/'proof.tar.gz'
assert archive.stat().st_size==8430601 and fsha(archive)=='ae107c048a692e7a2dc2ae70ea0cdf8e8f034c47dacfac59505bf1c5e3a07793'
seen=set();total=0
with tarfile.open(archive,'r|gz') as t:
 for member in t:
  assert member.isfile() and member.name not in seen and not member.name.startswith('/') and '..' not in Path(member.name).parts
  seen.add(member.name);data=t.extractfile(member).read()
  if member.name=='MANIFEST.json':assert data==raw and member.mode==0o644;continue
  row=d['physicalFiles'][member.name]
  assert len(data)==member.size==row['bytes'] and member.mode==row['mode'] and sha(data)==row['sha256']
  total+=len(data)
assert seen=={'MANIFEST.json'}|set(d['physicalFiles'])
by_hash={}
for row in d['externalArchives'].values():
 p=Path(row['path']);r=Path(row['manifestPath']).read_bytes()
 assert fsha(p)==row['archiveSha256'] and sha(r)==row['manifestSha256']
 by_hash[row['archiveSha256']]=json.loads(r)
def resolve(doc,logical,trail=()):
 assert (id(doc),logical) not in trail
 if 'logicalFiles' not in doc:return doc['files'][logical]
 row=doc['logicalFiles'][logical];storage=row['storage']
 if 'object' in storage:
  physical=doc['physicalFiles'][storage['object']]
  assert all(row[k]==physical[k] for k in ['sha256','bytes'])
 else:
  ref=doc['externalArchives'][storage['external']]
  prior=resolve(by_hash[ref['archiveSha256']],storage['member'],trail+((id(doc),logical),))
  assert all(row[k]==prior[k] for k in ['sha256','bytes','mode'])
 return row
local=external=0
for name,row in d['logicalFiles'].items():
 assert not name.startswith('/') and '..' not in Path(name).parts
 origin=resolve(d,name);storage=row['storage']
 if 'external' in storage:external+=1
 else:local+=1
 p=Path(row['sourcePath']);assert p.stat().st_size==row['bytes'] and fsha(p)==row['sha256'] and stat.S_IMODE(p.stat().st_mode)==row['mode'],name
 desc=row['sourceSymlink']
 if desc is None:assert not p.is_symlink(),name
 else:assert p.is_symlink() and str(p.readlink())==desc['target'],name
receipt={'result':'PASS_FOCUSED24_PORTABLE_FULL_STREAM_AND_LOGICAL_CUSTODY','archiveSha256':fsha(archive),'manifestSha256':sha(raw),'safeRegularMembers':len(seen),'physicalObjects':len(d['physicalFiles']),'physicalPayloadBytes':total,'logicalFiles':len(d['logicalFiles']),'localRefs':local,'externalRefs':external,'authenticatedBaseArchives':len(by_hash),'scientificOrExtractionCalls':0,'limits':d['scope']}
Path('/tmp/oba-sensor-fingerprint24-parent-portable-review-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
