"""Closed portable selected runtime/source evidence; no extraction/evaluator calls."""
import hashlib,io,json,shutil,tarfile
from pathlib import Path,PurePosixPath
B=Path(__file__).parent;OLD=Path('/tmp/oba-apar-sql-production-first-20261217');O=Path('/tmp/oba-apar-sql-production-portable-20261217');assert shutil.disk_usage(B).free>5*1024**3;O.mkdir();files={}
def sha(x):return hashlib.sha256(x).hexdigest()
def add(name,p):
 p=Path(p);q=PurePosixPath(name);assert name not in files and not q.is_absolute() and '..' not in q.parts and p.is_file() and not p.is_symlink(),name;files[name]=p
excluded={'root-source','production-env','unavailable-env','production-source','uv-cache','tmp','db','socket'}
for label,folder in [('first-epoch',OLD),('corrected-epoch',B)]:
 for p in folder.rglob('*'):
  rel=p.relative_to(folder)
  if rel.parts[0] in excluded or '__pycache__' in rel.parts or p.is_dir():continue
  add(label+'/'+rel.as_posix(),p)
 # Context selection closes exact corpus/producer/helper inputs without repacking
 # unused foreign-package archives. Full55252/55261-member hashes remain above.
 selected=json.loads((B/'portable-source-selection.json').read_bytes())['files']
 paths={r['path'] for r in selected}|{'conformance/tests/test_apar_sql_production_admission.py'}
 for path in sorted(paths):
  p=folder/'root-source'/path
  if p.is_file():add(label+'/root-source/'+path,p)
# Preserve the exact actual production artifacts, original contexts and all actual payloads.
for p in (OLD/'production-source').rglob('*'):
 if p.is_file():add('production-context/'+p.relative_to(OLD/'production-source').as_posix(),p)
r=json.loads((OLD/'artifact-receipt.json').read_bytes());site=OLD/'production-env/lib/python3.13/site-packages'
for name,h in r['payload'].items():assert sha((site/name).read_bytes())==h;add('installed/'+name,site/name)
add('installed/owned-readonly-dependencies.pth',site/'owned-readonly-dependencies.pth')
for p in (OLD/'unavailable-env/lib/python3.13/site-packages/apar').rglob('*'):
 if p.is_file() and '__pycache__' not in p.parts:add('unavailable-physical-variant/apar/'+p.relative_to(OLD/'unavailable-env/lib/python3.13/site-packages/apar').as_posix(),p)
# Original unchanged preaccess/bit controls and actual consumer sources referenced by commands.
P=Path('/tmp/oba-apar-sql-first-20261217')
for name in ('drivers','authority'):
 for p in (P/name).rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts:add('frozen-controls/'+name+'/'+p.relative_to(P/name).as_posix(),p)
for r in json.loads((B/'runtime-before-native.json').read_bytes())['files'].values():
 p=Path(r['path']);add('runtime/'+p.as_posix().lstrip('/'),p)
for name,r in json.loads((B/'postgres-binaries-before.json').read_bytes()).items():add('postgres-bin/'+name,Path(r['path']))
rows=[dict(path=n,bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for n,p in sorted(files.items())];raw=json.dumps(dict(members=rows,regularPayloads=len(rows),payloadBytes=sum(r['bytes'] for r in rows)),indent=2).encode()+b'\n';(O/'MANIFEST.json').write_bytes(raw);archive=O/'apar-sql-production-proof.tar.gz'
with tarfile.open(archive,'x:gz',compresslevel=6) as t:
 for r in rows:
  data=files[r['path']].read_bytes();assert len(data)==r['bytes'] and sha(data)==r['sha256'];info=tarfile.TarInfo(r['path']);info.size=len(data);info.mode=0o644;t.addfile(info,io.BytesIO(data))
 info=tarfile.TarInfo('MANIFEST.json');info.size=len(raw);info.mode=0o644;t.addfile(info,io.BytesIO(raw))
index={r['path']:r for r in rows};seen=set()
with tarfile.open(archive,'r:gz') as t:
 for m in t:
  assert m.isfile() and m.name not in seen;seen.add(m.name);q=PurePosixPath(m.name);assert not q.is_absolute() and '..' not in q.parts;data=t.extractfile(m).read()
  if m.name=='MANIFEST.json':assert data==raw
  else:assert len(data)==index[m.name]['bytes'] and sha(data)==index[m.name]['sha256']
assert seen==set(index)|{'MANIFEST.json'}
receipt=dict(archive=str(archive),archiveBytes=archive.stat().st_size,archiveSha256=sha(archive.read_bytes()),manifestSha256=sha(raw),payloadFiles=len(rows),payloadBytes=sum(r['bytes'] for r in rows),allMembersReread=True,source='da2f9cdfb5e700cfb0b09222ac65a23c8ea08c0c',artifactSource='ce519a6cce405499822e2f6dde43e6acf3057578',exclusions=['Owned stopped DB data/temp/venv scaffolding/cache; original retained externally','Unused foreign-language and historical-archive source context payloads; complete original-context hashes retained alongside exact relevant selected bytes','Not a hermetic OS/stdlib image'],candidateCalls=False)
(O/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
