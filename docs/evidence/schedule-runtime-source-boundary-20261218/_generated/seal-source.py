"""Seal closed source observation evidence, with outputs/stdout outside selected inputs."""
import hashlib,io,json,shutil,tarfile
from pathlib import Path
P=Path('/tmp/oba-schedule-sql-source-plan-20261218');D=P/'source/docs/evidence/schedule-runtime-source-boundary-20261218'
S=Path('/tmp/oba-schedule-source-boundary-sealed-inputs-20261218');O=Path('/tmp/oba-schedule-source-boundary-portable-20261218');S.mkdir();O.mkdir()
shutil.copytree(D,S/'evidence')
all_inputs={}
for A in [P/'source-boundary-actor',P/'source-boundary-actor-corrected1']:
 for row in json.loads((A/'SOURCE-RUNTIME-PINS.json').read_bytes())['inputs']:
  assert row['path'] not in all_inputs or all_inputs[row['path']]==row['sha256']
  all_inputs[row['path']]=row['sha256']
inputs=S/'runtime-and-inputs';inputs.mkdir();mapping=[]
for i,(name,expected) in enumerate(sorted(all_inputs.items())):
 p=Path(name);data=p.read_bytes();assert hashlib.sha256(data).hexdigest()==expected
 member=f'runtime-and-inputs/{i:04}-{p.name}';(S/member).write_bytes(data)
 mapping.append({'originalPath':name,'member':member,'sha256':expected,'bytes':len(data)})
(S/'EXTERNAL-INPUT-MEMBERS.json').write_text(json.dumps(mapping,indent=2)+'\n')
rows=[]
for p in sorted(S.rglob('*')):
 if p.is_file():
  assert not p.is_symlink();data=p.read_bytes();rows.append({'path':p.relative_to(S).as_posix(),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
manifest=json.dumps({'members':rows},indent=2).encode()+b'\n';(O/'MANIFEST.json').write_bytes(manifest)
archive=O/'schedule-source-boundary-proof.tar.gz'
with tarfile.open(archive,'x:gz') as tf:
 for row in rows:
  data=(S/row['path']).read_bytes();assert hashlib.sha256(data).hexdigest()==row['sha256']
  info=tarfile.TarInfo(row['path']);info.size=len(data);info.mode=0o644;tf.addfile(info,io.BytesIO(data))
 info=tarfile.TarInfo('MANIFEST.json');info.size=len(manifest);tf.addfile(info,io.BytesIO(manifest))
seen=set();lookup={r['path']:r for r in rows}
with tarfile.open(archive) as tf:
 for m in tf:
  assert m.isfile() and m.name not in seen and not m.name.startswith('/') and '..' not in Path(m.name).parts;seen.add(m.name);data=tf.extractfile(m).read()
  if m.name=='MANIFEST.json':assert data==manifest
  else:assert len(data)==lookup[m.name]['bytes'] and hashlib.sha256(data).hexdigest()==lookup[m.name]['sha256']
assert seen==set(lookup)|{'MANIFEST.json'}
r={'archive':str(archive),'archiveSha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'archiveBytes':archive.stat().st_size,'manifestSha256':hashlib.sha256(manifest).hexdigest(),'payloadMembers':len(rows),'payloadBytes':sum(r['bytes'] for r in rows),'allSafeUniqueRegularSizeHash':True,'frozenExternalInputs':len(mapping),'noDatabasePayload':True,'noNativeScientificQualification':True,'noModesOrHermeticRuntimeClaim':True}
(O/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
