"""Saved byte recipes only; no extraction, pickle loading or evaluation."""
from pathlib import Path
from collections import defaultdict
import json,hashlib,zipfile,tarfile
base=Path('/tmp/oba-utility-si-public-installed-portable-recipe-20261218')
objects=json.loads((base/'objects.json').read_bytes())
logical=json.loads((base/'LOGICAL-INDEX.json').read_bytes())
for key,row in objects.items():
 path=Path(row['source']);raw=path.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==key==row['sha256'] and len(raw)==row['bytes'],path
projections=defaultdict(dict)
for name,row in logical['members'].items():
 assert not name.startswith('/') and '..' not in Path(name).parts
 if row['kind']!='file':continue
 p=row['payload']
 if 'object' in p:
  source=objects[p['object']];assert source['sha256']==row['sha256'] and source['bytes']==row['bytes']
 else:
  key=(p['format'],p['archiveObject']);member=p['member'];value=(row['sha256'],row['bytes'])
  assert member not in projections[key] or projections[key][member]==value
  projections[key][member]=value
verified=0
for (fmt,key),members in projections.items():
 path=Path(objects[key]['source'])
 if fmt=='zip':
  with zipfile.ZipFile(path) as z:
   for name,(digest,size) in members.items():
    body=z.read(name);assert len(body)==size and hashlib.sha256(body).hexdigest()==digest
    verified+=1
 elif fmt=='tar':
  found=set()
  with tarfile.open(path,'r|gz') as t:
   for item in t:
    if item.name not in members:continue
    assert item.isfile() and item.name not in found
    found.add(item.name);body=t.extractfile(item).read();digest,size=members[item.name]
    assert len(body)==size and hashlib.sha256(body).hexdigest()==digest
    verified+=1
  assert found==set(members)
 else:raise AssertionError(fmt)
refs=json.loads((base/'dependency-references.json').read_bytes());maps={}
for archive in refs['archives']:
 path=Path(archive['receipt']['archive']);raw=(path.parent/'MANIFEST.json').read_bytes()
 assert hashlib.sha256(raw).hexdigest()==archive['manifestSha256']
 expected=archive['receipt'].get('sha256') or archive['receipt']['archiveSha256']
 with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==expected
 doc=json.loads(raw);maps[archive['label']]=doc.get('members',doc)
for path,row in refs['completeUsedRuntimeMap'].items():
 ref=row['preimage'];pinned=maps[ref['archive']][ref['member']]
 assert all(pinned[k]==row['pin'][k] for k in ['sha256','bytes','mode']),path
assert not refs['supplementPaths']
receipt=dict(result='PASS',objects=len(objects),logicalEntries=len(logical['members']),distinctZIPorTARMemberProjections=verified,runtimePinsMappedToIndependentlyHashedRequiredArchives=len(refs['completeUsedRuntimeMap']),requiredSeparateArchives=len(maps),scope='Full object and logical byte recipe verification; discovery contexts remain inventory/Git-reference-only and disposable DB storage excluded as declared',extractionOrScientificCalls=0)
Path(__file__).with_name('receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
