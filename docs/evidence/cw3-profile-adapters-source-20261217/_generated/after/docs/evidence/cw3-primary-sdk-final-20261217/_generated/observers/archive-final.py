"""Freeze actual package evidence only; excludes reproducible compilation caches."""
import hashlib,json,tarfile
from pathlib import Path
b=Path(__file__).parent;paths=set()
for p in b.iterdir():
 if p.is_file() and p.suffix in ('.json','.log','.py','.txt'):paths.add(p)
folders=['positive-python-v6-dist','unavailable-python-v6-dist','python-v6-positive21-first','rust-v6-dist','positive-rust-v6-dist','rust-v6-unavailable-first','positive-rust-v6-21-first','rust-portable-dist','rust-portable-full-used','rust-portable-msrv-bounds-used','positive-rust-portable-before-hexfix-dist','rust-final-dist','positive-rust-final-dist','positive-rust-final-21-first','rust-final-default-first','rust-final-standard-used','root-independent-source-review','v5-source-before-v6','v6-before-portable']
for name in folders:paths.update(p for p in (b/name).rglob('*') if p.is_file())
for root in [b/'rust-final-negatives',b/'rust-final-standard-sdk']:
 for p in root.rglob('*'):
  if not p.is_file() or 'target' in p.relative_to(root).parts:continue
  paths.add(p)
# Complete source math/metadata custody for both owned physical compositions.
for context in ['source','positive-source']:
 root=b/context
 for pattern in ['packages/python/src/open_building_analytics/condenser_water/**/*','packages/python/src/open_building_analytics/_cw3_primary_candidate/*','packages/rust/crates/oba-rules/src/condenser_water/**/*','packages/rust/crates/oba-rules/src/cw3_primary_candidate/*']:
  paths.update(p for p in root.glob(pattern) if p.is_file() and '__pycache__' not in p.parts)
 for name in ['Cargo.lock','Cargo.toml','packages/python/hatch_build.py','packages/python/pyproject.toml','packages/rust/crates/oba-rules/build.rs','packages/rust/crates/oba-rules/Cargo.toml','packages/rust/crates/oba-rules/NOTICE','scripts/sync_rust_package.py','scripts/rust_package/test_fixtures.py']:
  paths.add(root/name)
manifest={str(p.relative_to(b)):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(paths)}
m=b/'FINAL-PORTABLE-MANIFEST.json';m.write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
archive=b.parent/'oba-cw3-current-sdk-final-20261217.tar.gz'
with tarfile.open(archive,'w:gz') as t:
 for p in sorted(paths):t.add(p,arcname=p.relative_to(b).as_posix(),recursive=False)
 t.add(m,arcname=m.name,recursive=False)
r=dict(path=str(archive),bytes=archive.stat().st_size,sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),payloadMembers=len(manifest),payloadBytes=sum(r['bytes'] for r in manifest.values()),manifestSha256=hashlib.sha256(m.read_bytes()).hexdigest())
(b/'final-portable-receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
