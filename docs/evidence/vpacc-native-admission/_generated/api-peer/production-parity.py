from pathlib import Path
import hashlib,json,difflib
base=Path('/tmp/oba-vpacc-native-production-20261215');p=Path('/tmp/oba-vpacc-python-blind-20261215/vpacc_candidate');r=Path('/tmp/oba-vpacc-rust-blind-20261215/src');out=Path('/tmp/oba-vpacc-native-api-independent-peer-20261215/production-replay')
checks=[]
for name in ['evaluate.py','primitives/clock.py','primitives/finite.py','primitives/errors.py']:
 a=(p/name).read_bytes();b=(base/'packages/python/src/open_building_analytics/vpacc'/name).read_bytes();checks.append(dict(language='python',file=name,byteIdentical=a==b))
for name in ['admission.rs','config.rs','evaluate.rs']:
 a=(r/name).read_text();b=(base/'packages/rust/crates/oba-rules/src/vpacc'/name).read_text();normal=b.replace('super::','crate::').replace('super::{','crate::{')
 checks.append(dict(language='rust',file=name,identicalExceptModuleImports=a==normal))
 if a!=normal:(out/(name+'.parity.diff')).write_text(''.join(difflib.unified_diff(a.splitlines(True),normal.splitlines(True))))
for name in ['clock.rs','error.rs','rational.rs','mod.rs']:
 a=(r/'approved'/name).read_bytes();b=(base/'packages/rust/crates/oba-rules/src/vpacc/approved'/name).read_bytes();checks.append(dict(language='rust',file='approved/'+name,byteIdentical=a==b))
(out/'independent-source-parity.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,indent=2))
manifest={str(f.relative_to(out)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.iterdir()) if f.is_file() and f.name!='receipt-hashes.json'}
(out/'receipt-hashes.json').write_text(json.dumps(manifest,indent=2))
