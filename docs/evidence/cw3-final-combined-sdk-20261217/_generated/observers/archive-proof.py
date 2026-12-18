import gzip,hashlib,json,tarfile
from pathlib import Path
b=Path(__file__).parent;chosen={}
def select(p):
 if p.is_file():chosen[p.relative_to(b).as_posix()]=p
for p in b.iterdir():
 if p.is_file() and p.name not in ['source-before.json'] and p.suffix in ['.py','.json','.log','.crate','.toml','.stdout','.stderr','.bin']:select(p)
select(b/'source-before.json')
for folder in ['core-public21','used-packaged-tests','rust-observer']:
 for p in (b/folder).rglob('*'):select(p)
for p in b.iterdir():
 if p.name.startswith('used-') and p.is_file():select(p)
for p in (b/'python-sdk').iterdir():
 if p.is_file():select(p)
for p in (b/'rust-sdk').iterdir():
 if p.is_file():select(p)
for p in (b/'rust-sdk/oba-rules-0.1.0').rglob('*'):
 if 'target' not in p.relative_to(b/'rust-sdk/oba-rules-0.1.0').parts:select(p)
for folder in ['core-consumer','cli-source','rust-nim-consumer']:
 for p in (b/folder).rglob('*'):
  if 'target' not in p.relative_to(b/folder).parts:select(p)
# Exact changed physical files + manifest suffice with the independently verified
# six-file-only delta from the complete extracted original included above.
delta=json.loads((b/'source-after.json').read_bytes())['nimFixtureOnlySixMetadataDifferences']
for name in delta:select(b/'rust-nim-physical'/name)
entries=[]
for name,p in sorted(chosen.items()):
 assert not p.is_symlink(),name
 entries.append({'path':name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
manifest={'formatVersion':1,'scope':'current ce519 SDK/artifacts/captures; no compilation caches or installed venv; complete source snapshot externally retained and full source file pins included','files':entries}
body=(json.dumps(manifest,indent=2)+'\n').encode();(b/'MANIFEST.json').write_bytes(body)
archive=b.parent/'oba-cw3-final-combined-sdk-proof-20261217.tar.gz'
with tarfile.open(archive,'w:gz',compresslevel=6) as t:
 for name,p in sorted(chosen.items()):t.add(p,arcname=name,recursive=False)
 t.add(b/'MANIFEST.json',arcname='MANIFEST.json',recursive=False)
expected={r['path']:r for r in entries};seen=set()
with tarfile.open(archive,'r:gz') as t:
 for m in t:
  assert m.isfile() and m.name not in seen and not Path(m.name).is_absolute() and '..' not in Path(m.name).parts,m.name
  seen.add(m.name);raw=t.extractfile(m).read()
  if m.name=='MANIFEST.json':assert raw==body
  else:assert len(raw)==expected[m.name]['bytes'] and hashlib.sha256(raw).hexdigest()==expected[m.name]['sha256'],m.name
assert seen==set(expected)|{'MANIFEST.json'}
receipt={'archive':str(archive),'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'payloadFiles':len(entries),'payloadBytes':sum(r['bytes'] for r in entries),'manifestSha256':hashlib.sha256(body).hexdigest(),'safeUniqueRegularAllHashesVerified':True,'sourceCommit':'ce519a6cce405499822e2f6dde43e6acf3057578','sourceSnapshotExternal':str(b/'source')}
(b/'archive-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
