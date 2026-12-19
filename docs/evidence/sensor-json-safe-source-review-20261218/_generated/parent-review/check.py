import hashlib,json,subprocess
from pathlib import Path
root=Path('/tmp/oba-oa1-contract-draft-20261216')
area=root/'docs/plans/rust-sensor-sweeps-native-20261217/mixed-fingerprint-source'
sha=lambda b:hashlib.sha256(b).hexdigest()
checkpoint=area/'_generated/json-safe-source-checkpoint.json'
assert sha(checkpoint.read_bytes())=='01cb7ed9dc9698dbb93714d80c84d23cca0a0748f2f879477fa0e6728d435554'
record=json.loads(checkpoint.read_bytes())
for row in record['sourceChanges']:
 path=root/row['path'];raw=path.read_bytes()
 assert len(raw)==row['after']['bytes'] and sha(raw)==row['after']['sha256']
 if row['before']:
  old=subprocess.run(['git','show','92dc08c2edb10a759b5f9b1eb8791a0d265b9cf8:'+row['path']],cwd=root,check=True,stdout=subprocess.PIPE).stdout
  assert len(old)==row['before']['bytes'] and sha(old)==row['before']['sha256']
 assert len(raw.splitlines())<500
for row in record['unchangedOwners']:
 raw=(root/row['path']).read_bytes()
 old=subprocess.run(['git','show','92dc08c2edb10a759b5f9b1eb8791a0d265b9cf8:'+row['path']],cwd=root,check=True,stdout=subprocess.PIPE).stdout
 assert raw==old and len(raw)==row['bytes'] and sha(raw)==row['sha256']
controls=(area/'_generated/json-safe-controls.json').read_bytes()
assert sha(controls)=='d4a93632f14d431dbbed0be7e79a83a8cfb1a6340abb39d0bcae957a67d4bf7f'
assert subprocess.run(['git','merge-base','--is-ancestor','f8a30e574','ee1e5035753a641cf6cbf4ee878dd9cf5e2bfec9'],cwd=root).returncode==0
finding=json.loads((area/'_generated/json-safe-source-finding.json').read_bytes())
for row in finding['authenticatedOriginalSources']:
 p=Path(row['path']);raw=p.read_bytes()
 assert len(raw)==row['actual']['bytes'] and sha(raw)==row['actual']['sha256']
text=(root/'packages/rust/crates/oba-rules/src/sensor_sweeps_candidate/fingerprint_safe.rs').read_text()
assert 'fn key_text' in text and 'let key = key_text(key);\n        let value = safe(value, &key)?;\n        put(&mut entries, key, value);' in text
receipt={'result':'PASS_BOUNDED_SOURCE_REVIEW_ONLY','changedOwners':4,'unchangedConstructorRunnerEscapeOwners':3,'correctedPrefrozenControls':24,'sourceWitnessFiles':len(finding['authenticatedOriginalSources']),'sourceCheckpointSha256':sha(checkpoint.read_bytes()),'compilerOrScientificCalls':0,'review':'Reached Source calls json_safe(params) before sorted JSON. Builtin key spelling, first collision position, nested scalar/list/dict recursion and nonfinite-null values inspected. Constructor and confirmation priority unchanged. Wrong TypeError draft remains unexecuted history.','held':'NaN construction/identity, huge-integer runtime formatting, wider timestamp/provider/nullability owners and actual changed-source qualification remain open.'}
Path('/tmp/oba-rust-json-safe-source-parent-review-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
