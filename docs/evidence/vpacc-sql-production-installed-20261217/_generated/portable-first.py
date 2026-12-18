"""Portable saved-only production proof; exact raw bodies and qualified relevant closure."""
import hashlib,io,json,shutil,tarfile
from pathlib import Path,PurePosixPath
B=Path(__file__).parent;O=Path('/tmp/oba-vpacc-sql-production-portable-20261217');assert shutil.disk_usage(B).free>3*1024**3;O.mkdir();files={}
def sha(b):return hashlib.sha256(b).hexdigest()
def add(n,p):
 p=Path(p);q=PurePosixPath(n);assert n not in files and not q.is_absolute() and '..' not in q.parts and p.is_file() and not p.is_symlink(),n;files[n]=p
excluded={'root-source','production-env','default-env','extracted-env','forged-env','tmp','db','socket'}
for p in B.rglob('*'):
 rel=p.relative_to(B)
 if rel.parts[0] in excluded or '__pycache__' in rel.parts or not p.is_file():continue
 add('campaign/'+rel.as_posix(),p)
selected=json.loads((B/'portable-source-selection.json').read_bytes())['files']
for r in selected:add('source/'+r['path'],B/'root-source'/r['path'])
for engine in ('postgres','duckdb'):
 for suffix in ('','.vpacc-first.jsonl','.apar-first.jsonl'):
  p=B/'root-source/conformance/results'/('sql-'+engine+'.json'+suffix);add('actual-reports/'+p.name,p)
for phase in ('production','default'):
 receipt=json.loads((B/(phase+'-artifact-receipt.json')).read_bytes());site=B/(phase+'-env/lib/python3.13/site-packages')
 for name,h in receipt['payload'].items():assert sha((site/name).read_bytes())==h;add('installed/'+phase+'/'+name,site/name)
 add('installed/'+phase+'/owned-readonly-dependencies.pth',site/'owned-readonly-dependencies.pth')
receipt=json.loads((B/'extracted-artifact-receipt.json').read_bytes());site=B/'extracted-env/lib/python3.13/site-packages'
for name,h in receipt['payload'].items():assert sha((site/name).read_bytes())==h;add('installed/extracted/'+name,site/name)
for p in (B/'forged-env/lib/python3.13/site-packages/vpacc').rglob('*'):
 if p.is_file() and '__pycache__' not in p.parts:add('installed/forged/'+p.relative_to(B/'forged-env/lib/python3.13/site-packages').as_posix(),p)
for r in json.loads((B/'runtime-before-native.json').read_bytes())['files'].values():
 p=Path(r['path']);add('runtime/'+p.as_posix().lstrip('/'),p)
for name,r in json.loads((B/'postgres-binaries-before.json').read_bytes()).items():add('postgres-bin/'+name,Path(r['path']))
# Reused APAR current correspondence is explicitly checked before this campaign.
apar=json.loads((B/'logs/apar-current-artifact-gate-first.stdout').read_bytes());root=Path(apar['root'])
for name,h in apar['files'].items():assert sha((root/name).read_bytes())==h;add('revalidated-apar-installed/'+name,root/name)
peer=Path('/tmp/oba-vpacc-sql-production-independent-source-review-20261217')
if peer.is_dir():
 for p in peer.rglob('*'):
  if p.is_file():add('independent-source-review/'+p.relative_to(peer).as_posix(),p)
# Independent original bit calibration ledger used before any detector calls.
p=Path('/tmp/oba-apar-sql-first-20261217/authority/docs/evidence/apar-sql-native-20261217/_generated/transport-controls-before.json');add('frozen-transport-controls.json',p)
rows=[dict(path=n,bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for n,p in sorted(files.items())];raw=(json.dumps(dict(members=rows,regularPayloads=len(rows),payloadBytes=sum(r['bytes'] for r in rows)),indent=2)+'\n').encode();(O/'MANIFEST.json').write_bytes(raw);archive=O/'vpacc-sql-production-proof.tar.gz'
with tarfile.open(archive,'x:gz',compresslevel=6) as t:
 for r in rows:
  b=files[r['path']].read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256'];info=tarfile.TarInfo(r['path']);info.size=len(b);info.mode=0o644;t.addfile(info,io.BytesIO(b))
 info=tarfile.TarInfo('MANIFEST.json');info.size=len(raw);info.mode=0o644;t.addfile(info,io.BytesIO(raw))
index={r['path']:r for r in rows};seen=set()
with tarfile.open(archive,'r:gz') as t:
 for m in t:
  assert m.isfile() and m.name not in seen;seen.add(m.name);q=PurePosixPath(m.name);assert not q.is_absolute() and '..' not in q.parts;b=t.extractfile(m).read()
  if m.name=='MANIFEST.json':assert b==raw
  else:assert len(b)==index[m.name]['bytes'] and sha(b)==index[m.name]['sha256']
assert seen==set(index)|{'MANIFEST.json'}
receipt=dict(source='7a87f8e980053f76b237156dbf359ca56c7bb8a9',archive=str(archive),archiveBytes=archive.stat().st_size,archiveSha256=sha(archive.read_bytes()),manifestSha256=sha(raw),payloadFiles=len(rows),payloadBytes=sum(r['bytes'] for r in rows),allMembersReread=True,noCandidateCalls=True,exclusions=['Full unused foreign/large historical generated source payloads: exact55962 original-context source hashes retained and actual15340 SQL digest paths+selected dependencies byte-copied','Stopped disposable PostgreSQL data/temp/venv scaffolding and cached dependency downloads','Not a hermetic operating system/standard library image'],scope='Fresh actual production wheel/sdist/extracted/noneditable, metadata29+CLI6, both transport6, maintained portability invokes ordinary PG68/2001 and Duck47/1429 once; complete independent original73 VPACC bodies each; no private85/115 replay')
(O/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
