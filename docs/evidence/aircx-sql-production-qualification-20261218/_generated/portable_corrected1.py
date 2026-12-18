"""Bounded immutable production/default saved proof; no evaluator or database calls."""
import hashlib,io,json,shutil,tarfile
from pathlib import Path,PurePosixPath
B=Path(__file__).parent;D=Path('/tmp/oba-aircx-sql-default-449-first-20261218');O=Path('/tmp/oba-aircx-sql-production-portable-corrected1-20261218')
assert shutil.disk_usage(B).free>5*1024**3;O.mkdir();files={}
def sha(b):return hashlib.sha256(b).hexdigest()
def add(name,path):
 p=Path(path);q=PurePosixPath(name)
 assert name not in files and not q.is_absolute() and '..' not in q.parts and p.is_file() and not p.is_symlink(),name
 files[name]=p
exclude={'root-source','production-env','extracted-env','forged-env','tmp','db','socket'}
for p in B.rglob('*'):
 rel=p.relative_to(B)
 if rel.parts[0] in exclude or '__pycache__' in rel.parts or not p.is_file() or rel.as_posix() in {'portable-corrected1.stdout','portable-corrected1.stderr'}:continue
 add('campaign/'+rel.as_posix(),p)
for row in json.loads((B/'portable-source-selection.json').read_bytes())['files']:
 p=B/'root-source'/row['path'];assert p.stat().st_size==row['bytes'] and sha(p.read_bytes())==row['sha256'];add('source/'+row['path'],p)
for engine in ('postgres','duckdb'):
 for suffix in ('','.aircx-first.jsonl','.apar-first.jsonl','.vpacc-first.jsonl'):
  p=B/'root-source/conformance/results'/('sql-'+engine+'.json'+suffix);add('actual-reports/'+p.name,p)
for phase in ('production','extracted','forged'):
 site=B/(phase+'-env/lib/python3.13/site-packages')
 for p in (site/'aircx').rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts:add('installed/'+phase+'/'+p.relative_to(site).as_posix(),p)
 for p in site.glob('oba_native_aircx_sql-*.dist-info/*'):
  if p.is_file():add('installed/'+phase+'/'+p.relative_to(site).as_posix(),p)
 add('installed/'+phase+'/owned-readonly-dependencies.pth',site/'owned-readonly-dependencies.pth')
for row in json.loads((B/'runtime-before-native.json').read_bytes())['files'].values():
 add('runtime/'+Path(row['path']).as_posix().lstrip('/'),Path(row['path']))
for name,row in json.loads((B/'postgres-binaries-before.json').read_bytes()).items():add('postgres-bin/'+name,Path(row['path']))
# Default449 epoch remains dated, with original failure/controls and both noneditable payloads.
for p in D.rglob('*'):
 rel=p.relative_to(D)
 if rel.parts[0] in {'default-env','rebuilt-env'} or '__pycache__' in rel.parts or not p.is_file():continue
 add('default449/'+rel.as_posix(),p)
for phase in ('default','rebuilt'):
 site=D/(phase+'-env/lib/python3.13/site-packages')
 for p in (site/'aircx').rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts:add('default449-installed/'+phase+'/'+p.relative_to(site).as_posix(),p)
 for p in site.glob('oba_native_aircx_sql-*.dist-info/*'):
  if p.is_file():add('default449-installed/'+phase+'/'+p.relative_to(site).as_posix(),p)
 add('default449-installed/'+phase+'/owned-readonly-dependencies.pth',site/'owned-readonly-dependencies.pth')
rows=[dict(path=n,bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for n,p in sorted(files.items())]
manifest=(json.dumps(dict(members=rows,regularPayloads=len(rows),payloadBytes=sum(r['bytes'] for r in rows)),indent=2)+'\n').encode();(O/'MANIFEST.json').write_bytes(manifest);archive=O/'aircx-sql-production-proof.tar.gz'
with tarfile.open(archive,'x:gz',compresslevel=6) as tf:
 for row in rows:
  body=files[row['path']].read_bytes();assert len(body)==row['bytes'] and sha(body)==row['sha256'];m=tarfile.TarInfo(row['path']);m.size=len(body);m.mode=0o644;tf.addfile(m,io.BytesIO(body))
 m=tarfile.TarInfo('MANIFEST.json');m.size=len(manifest);m.mode=0o644;tf.addfile(m,io.BytesIO(manifest))
expected={r['path']:r for r in rows};seen=set()
with tarfile.open(archive,'r:gz') as tf:
 for m in tf:
  q=PurePosixPath(m.name);assert m.isfile() and m.name not in seen and not q.is_absolute() and '..' not in q.parts;seen.add(m.name);body=tf.extractfile(m).read()
  if m.name=='MANIFEST.json':assert body==manifest
  else:assert len(body)==expected[m.name]['bytes'] and sha(body)==expected[m.name]['sha256']
assert seen==set(expected)|{'MANIFEST.json'}
receipt=dict(source='4836a2ab589970f100a22deba57f63e3127ad01a',archive=str(archive),archiveSha256=sha(archive.read_bytes()),archiveBytes=archive.stat().st_size,manifestSha256=sha(manifest),payloadFiles=len(rows),payloadBytes=sum(r['bytes'] for r in rows),allPayloadMembersReread=True,sourceSelectedMembers=len(json.loads((B/'portable-source-selection.json').read_bytes())['files']),fullOrdinarySourceMembersPinned=56502,scope='Current production ordinary PG85/2455 Duck64/1883, all908 AIRCx whole bodies and prior-family sidecars; dated449 default52API+4CLI; no candidate replay by packer',exclusions=['Full unused foreign/historical large archive payloads remain in external exact ordinary context and full56502 source manifest; all actual16069 SQL digest paths and explicit package/guard closure included','Stopped disposable PG data, sockets, temporary inputs and venv scaffolding/symlinks; available selected runtime files and actual packages materialized','No hermetic operating system/standard library or file-mode qualification claim'])
(O/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
