from pathlib import Path
import hashlib,json,subprocess
r=Path(__file__).resolve().parents[4];d=r/'docs/evidence/openfdd-economizer-rust-admin-overlay';base='0346759e4a6e124105a6956e33794c8dcb2462f6'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
protected=['Cargo.lock','Cargo.toml','rules','spec','conformance','packages/r','packages/rust/crates/oba-rules/src/screening_profile.rs','packages/rust/crates/oba-rules/src/source_screening','packages/rust/crates/oba-rules/src/economizer_screening/kernel.rs','packages/rust/crates/oba-rules/src/economizer_screening/frame.rs','packages/rust/crates/oba-rules/src/economizer_screening/config.rs','packages/rust/crates/oba-rules/src/economizer_screening/clock.rs','packages/rust/crates/oba-rules/src/economizer_screening/error.rs','packages/rust/crates/oba-rules/src/economizer_screening/numeric.rs','packages/rust/crates/oba-rules/src/economizer_screening/literals.rs','packages/rust/crates/oba-rules/src/economizer_screening/bindings','packages/rust/crates/oba-rules/src/economizer_screening/metadata','packages/rust/crates/oba-rules/bundle']
assert subprocess.check_output(['git','diff',base,'--',*protected],cwd=r)==b''
old=(d/'_generated/before-mod.rs').read_text();new=(r/'packages/rust/crates/oba-rules/src/economizer_screening/mod.rs').read_text()
assert old.split('fn check_identity(',1)[0]==new.split('fn check_identity(',1)[0]
assert old.split('fn trusted_rule(',1)[1]==new.split('fn trusted_rule(',1)[1]
changed=['packages/rust/crates/oba-rules/src/economizer_screening/mod.rs','packages/rust/crates/oba-rules/src/economizer_screening/public_controls.rs','scripts/rust_package/consumer.rs']
for x in ['tampered-wasm-first.json','nim-wasm-first.json']:
 v=json.loads((d/'_generated'/x).read_text());assert v['passed']==90 and v['failed']==0 and v['getters']==0
external=[]
p=Path('/tmp/oba-economizer-rust-admin-proof-20261215')
for q in [p/'input-freeze.json',p/'prepare.py',p/'negative.cjs',p/'consumer/src/main.rs',p/'consumer/Cargo.toml']:
 external.append({'path':str(q),'sha256':sha(q)})
for folder in ['nim-wasm','tampered-wasm']:
 for q in sorted((p/folder).iterdir()):
  if q.is_file():external.append({'path':str(q),'sha256':sha(q)})
files=changed+[str(q.relative_to(r)) for q in d.rglob('*') if q.is_file() and q.name!='manifest.json']
m={'scope':'Administrative error vocabulary/pointer parity only; no scientific or capability change','parentHead':base,'runtimeChangedOnlyCheckIdentity':True,'protectedPathsByteUnchanged':protected,'crossLanguageContract':'admin-error-contract.json','actualWasmNegativeChecks':180,'getterTouches':0,'files':[{'path':q,'sha256':sha(r/q)} for q in sorted(files)],'externalFixtureAndActualArtifactPins':external}
(d/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');print(sha(d/'manifest.json'))
