"""Independent archive stream/reference/current-source custody; no extraction or evaluation."""
from pathlib import Path
import json,hashlib,tarfile,stat
p=Path('/tmp/oba-sensor98-portable-20261218');raw=(p/'MANIFEST.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='87d6bca493e1186ab249bcc82763ed9a57aded89d6b98965a1ce13af630cd97c'
doc=json.loads(raw);expected=doc['physicalFiles'];archive=p/'proof.tar.gz'
with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='22cab93505732605ceb5b1d79c2ed87233b636e6d86bf241e20632db166d964d'
seen=set();total=0
with tarfile.open(archive,'r|gz') as t:
 for m in t:
  assert m.isfile() and m.name not in seen and not m.name.startswith('/') and '..' not in Path(m.name).parts
  seen.add(m.name);body=t.extractfile(m).read()
  if m.name=='MANIFEST.json':assert body==raw
  else:
   e=expected[m.name]
   assert len(body)==m.size==e['bytes'] and m.mode==e['mode'] and hashlib.sha256(body).hexdigest()==e['sha256']
   total+=len(body)
assert seen==set(expected)|{'MANIFEST.json'}
external={}
for key,ref in doc['externalArchives'].items():
 a=Path(ref['path']);r=Path(ref['manifestPath']).read_bytes()
 assert hashlib.sha256(r).hexdigest()==ref['manifestSha256']
 with a.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==ref['archiveSha256']
 data=json.loads(r);external[key]=data.get('files',data)
counts={'local':0,'external':0}
for name,row in doc['logicalFiles'].items():
 assert not name.startswith('/') and '..' not in Path(name).parts
 storage=row['storage']
 if 'external' in storage:
  origin=external[storage['external']][storage['member']];counts['external']+=1;keys=['sha256','bytes','mode']
 else:
  origin=expected[storage['object']];counts['local']+=1;keys=['sha256','bytes']
 assert all(origin[k]==row[k] for k in keys),name
 source=Path(row['sourcePath']);body=source.read_bytes()
 assert len(body)==row['bytes'] and hashlib.sha256(body).hexdigest()==row['sha256'] and stat.S_IMODE(source.stat().st_mode)==row['mode'],name
 desc=row['sourceSymlink']
 if desc is None:assert not source.is_symlink(),name
 else:
  assert source.is_symlink() and str(source.readlink())==desc['target'],name
r=dict(result='PASS_PORTABLE98',archiveSHA256='22cab93505732605ceb5b1d79c2ed87233b636e6d86bf241e20632db166d964d',payloadObjects=len(expected),physicalMembers=len(seen),payloadBytes=total,logicalFiles=len(doc['logicalFiles']),references=counts,allPhysicalSafeUniqueRegularModeSizeHashAndExactManifest=True,externalArchiveAndManifestHashesReconfirmed=True,allLogicalByteModeRefsAndCurrentOriginalsAndSymlinksVerified=True,scientificOrExtractionCalls=0,scope=doc['scope'],parentCheckerCorrection='Initial checker assumed local storage.member; corrected to declared storage.object; no payload or scientific changes')
Path(__file__).with_name('receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
