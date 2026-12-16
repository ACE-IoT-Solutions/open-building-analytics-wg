import hashlib,json,subprocess,tarfile,shutil
from pathlib import Path
root=Path('/tmp/oba-szvav-input-map-reuse-20261216');base=root/'docs/evidence/szvav-input-map-reuse-20261216';out=base/'_generated';out.mkdir(parents=True,exist_ok=False)
assert shutil.disk_usage('/tmp').free>=3*1024**3
items={}
def add(name,p):
 p=Path(p);assert p.is_file() and not p.is_symlink();assert name not in items;items[name]=p
add('source/fold.rs',root/'packages/rust/crates/oba-rules/src/unitary_szvav/fold.rs')
for folder,label in [('/tmp/oba-szvav-input-map-native-raw-proof-20261216','raw-proof'),('/tmp/oba-szvav-input-map-native-proof-20261216','first-framing-failure'),('/tmp/oba-szvav-input-map-independent-source-review-20261216','source-peer'),('/tmp/oba-szvav-input-map-native-independent-review-20261216','native-peer')]:
 for p in Path(folder).rglob('*'):
  if p.is_file():add(label+'/'+p.relative_to(folder).as_posix(),p)
crate=Path('/tmp/oba-szvav-input-map-raw-consumer-20261216')
for p in ['Cargo.toml','Cargo.lock','src/main.rs']:add('consumer/'+p,crate/p)
for p in Path('/tmp').glob('oba-szvav-input-map*.log'):
 add('logs/'+p.name,p)
for p in ['oba-szvav-input-map-reuse-global-first-20261216.json','oba-szvav-input-map-reuse-profile-runtime-corrected-20261216.json','oba-input-map-incremental-cleanup-20261216.json']:
 add('receipts/'+p,Path('/tmp')/p)
for p in ['oba-szvav-input-map-native-check-20261216.py','oba-szvav-input-map-native-raw-check-20261216.py']:
 add('drivers/'+p,Path('/tmp')/p)
add('actual-used/oba-cli','/tmp/oba-native-integration-typed-rust-20261216/debug/oba-cli')
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
records=[{'path':name,'bytes':p.stat().st_size,'sha256':sha(p),'sourcePath':str(p)} for name,p in sorted(items.items())]
(out/'members.json').write_text(json.dumps({'files':records},indent=2)+'\n')
archive=out/'native-proof.tar.gz'
with tarfile.open(archive,'x:gz') as t:
 for name,p in sorted(items.items()):t.add(p,arcname=name,recursive=False)
seen=set()
with tarfile.open(archive,'r:gz') as t:
 expected={r['path']:r for r in records}
 for m in t:
  assert m.isfile() and m.name in expected and m.name not in seen;seen.add(m.name)
  r=expected[m.name];assert m.size==r['bytes'];assert hashlib.file_digest(t.extractfile(m),'sha256').hexdigest()==r['sha256']
assert seen==set(items)
receipt={'sourceCommit':subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip(),'baselineCommit':'689bea05b04d017dffdbbe4477fc3a0e67bdc3a3','sourceChange':'Only Inputs construction moved before outer row loop','archiveSha256':sha(archive),'archiveBytes':archive.stat().st_size,'membersReread':len(seen),'rustTests':301,'globalConformance':3405,'profileConformance':253,'nativeByteCases':313,'largeFullByteCases':36,'wasmBrowserTimingRuns':0,'firstFailuresPreserved':['System Python lacked jsonschema before profile execution','Initial driver incorrectly fed multiline raw JSON into JSONL CLI; corrected raw-string outer consumer without source/expected changes'],'peerScope':'Source/key-invariance and saved native byte/source-build custody; no replay by reviewer'}
(base/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(receipt)
