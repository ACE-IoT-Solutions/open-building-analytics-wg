from pathlib import Path
import hashlib,json
p=Path('/tmp/oba-sensor-spike-alignment-message-successor-precall-20261218')
r=Path('/tmp/oba-oa1-contract-draft-20261216')
h=lambda b:hashlib.sha256(b).hexdigest()
expected={'lib-check':'2a5f4a45041a1b6a1df91d7c18e287ce6afd307da70f52c87229439115475bf6','test-no-run':'3cc040c2035dfc89a91778a86d92146daebd9aa08e94a2985766dbe13a20ab5d'}
for phase,sha in expected.items():
 raw=(p/phase/'launch-before.json').read_bytes();assert h(raw)==sha
 v=json.loads(raw)
 for name,digest in v['pins'].items():assert h((p/name).read_bytes())==digest,name
 assert not (p/phase/'first').exists()
 for name in ['launch.py','freeze.py','custody.py']:
  assert (p/name).read_bytes()==(Path('/tmp/oba-sensor-spike-history-verification-precall-20261218')/name).read_bytes()
 assert v['argv'][2]==('check' if phase=='lib-check' else 'test') and '--offline' in v['argv'] and '--locked' in v['argv']
 assert '--no-run' in v['argv'] if phase=='test-no-run' else '--no-run' not in v['argv']
source=r/'packages/rust/crates/oba-rules/src/sensor_sweeps_candidate'
for name,sha in {'datetime_alignment.rs':'dc433471e681ba6d72d64e0d6be15e9eb4d8369bd65fedcebe9f17f0a676065a','datetime_alignment_controls.rs':'b011a2f162f2ef402ff9c3297cdc787169bce8eb0584fa836128f7f79926f4d9','data/spike-alignment-controls.json':'54bbd768161191c08aaa94557991ddd9cdfb605a36ed045b13778d871fb5a98a','data/spike-alignment-messages.json':'802b4a9d2e3b75f28a74c0afb99ecd0ce47659601e467ea94b6ea3bf724c1c8d'}.items():assert h((source/name).read_bytes())==sha
m=json.loads((source/'data/spike-alignment-messages.json').read_bytes())
assert m['messages']=={'DuplicateSource':'cannot reindex on an axis with duplicate labels','AssignmentLength':'cannot set using a list-like indexer with a different length than the value'}
for row in m['sourcePins']:
 a=Path(row['path']);assert a.stat().st_size==row['bytes'] and h(a.read_bytes())==row['sha256']
receipt={'status':'SOURCE_REVIEW_CLEAR','controls':11,'expectedRawRecords':33,'independentLiteralErrorMessages':True,'packetShas':expected,'scope':'Compilation only; actual binary requires separate native launch review','nativeCalls':0}
Path('/tmp/oba-spike-alignment-compile-parent-prereview-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
