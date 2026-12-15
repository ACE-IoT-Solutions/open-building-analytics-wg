from pathlib import Path
import shutil,hashlib,json,sys
R=Path('/tmp/oba-vpacc-native-production-20261215');O=Path('/tmp/oba-vpacc-rust-package-proof-20261215');S=O/'snapshot';S.mkdir()
for name in ['Cargo.toml','Cargo.lock','LICENSE']:
 shutil.copyfile(R/name,S/name)
for name in ['packages/rust','spec','rules','conformance','scripts/rust_package']:
 shutil.copytree(R/name,S/name,ignore=shutil.ignore_patterns('target','__pycache__','results','node_modules','pkg'))
for name in ['vpacc-rich-hand-contracts','vpacc-rich-supplement']:
 source=Path('docs/evidence')/name/'_generated';shutil.copytree(R/source,S/source)
files=[{'path':str(p.relative_to(S)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(S.rglob('*')) if p.is_file()]
(O/'_generated/input-snapshot.json').write_text(json.dumps(files,indent=2)+'\n')
print(len(files))
