import hashlib,json,subprocess,tarfile,shutil
from pathlib import Path
root=Path('/tmp/oba-szvav-input-map-reuse-20261216');base=root/'docs/evidence/szvav-bank-capture-native-20261216';out=base/'_generated';out.mkdir(parents=True,exist_ok=False)
assert shutil.disk_usage('/tmp').free>=3*1024**3
items={}
def add(name,p):
 p=Path(p);assert p.is_file() and not p.is_symlink();assert name not in items;items[name]=p
add('source/fold.rs',root/'packages/rust/crates/oba-rules/src/unitary_szvav/fold.rs')
add('source/bank.rs',root/'packages/rust/crates/oba-rules/src/unitary_szvav/bank.rs')
add('unexecuted-per-bank-prototype.patch','/tmp/oba-bank-local-scratch-unexecuted-draft-20261216.patch')
for folder,label in [('/tmp/oba-bank-capture-native-raw-proof-20261216','raw-proof'),('/tmp/oba-szvav-shared-scratch-capture-source-review-20261216','source-peer'),('/tmp/oba-bank-capture-native-independent-review-20261216','native-peer'),('/tmp/oba-szvav-bank-scratch-design-review-20261216','design-peer')]:
 for p in Path(folder).rglob('*'):
  if p.is_file():add(label+'/'+p.relative_to(folder).as_posix(),p)
crate=Path('/tmp/oba-bank-capture-raw-consumer-20261216')
for p in ['Cargo.toml','Cargo.lock','src/main.rs']:add('consumer/'+p,crate/p)
for p in Path('/tmp').glob('oba-bank-*.log'):
 add('logs/'+p.name,p)
for p in ['oba-bank-capture-global-first-20261216.json','oba-bank-capture-profile-first-20261216.json','oba-bank-scratch-global-first-20261216.json','oba-bank-scratch-profile-first-20261216.json']:
 add('receipts/'+p,Path('/tmp')/p)
for p in ['oba-bank-capture-native-raw-check-20261216.py']:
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
receipt={'sourceCommit':subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip(),'baselineCommit':'a5d255bdb11a15c39759ee21d0d7b651415b685e','sourceChange':'One request-local mean scratch plus direct typed cut0 capture; expressions and iteration unchanged','archiveSha256':sha(archive),'archiveBytes':archive.stat().st_size,'membersReread':len(seen),'rustTests':302,'globalConformance':3405,'profileConformance':253,'nativeByteCases':313,'largeFullByteCases':36,'wasmBrowserTimingRuns':0,'finalCompoundFirstFailures':[], 'interimScratchChecks':'Distinct first 5e6 native checks preserved; stronger poison control reran full302 after a test-only change', 'unexecutedPrototype':'Per-bank scratch draft never compiled or evaluated; one shared request cache chosen to avoid sum-of-bank capacity retention','peerScope':'Source/key-invariance and saved native byte/source-build custody; no replay by reviewer'}
(base/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(receipt)
