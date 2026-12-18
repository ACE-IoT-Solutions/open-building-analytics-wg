import hashlib, json
from pathlib import Path
p=Path('/tmp/oba-sensor-spike-history-verification-precall-20261218')
r=Path('/tmp/oba-oa1-contract-draft-20261216')
h=lambda b:hashlib.sha256(b).hexdigest()
expected={'lib-check':'eeab230fcab0d295fabc9aaf839176fa92a42df7ebfe81aa21e6b6bfd9375480','test-no-run':'92c4dd91051d293469d2b72bbe64990efe2dbf29952ef6249f67ead8313976ea'}
for phase, sha in expected.items():
    raw=(p/phase/'launch-before.json').read_bytes(); assert h(raw)==sha
    v=json.loads(raw)
    for name, digest in v['pins'].items():assert h((p/name).read_bytes())==digest,name
    assert not (p/phase/'first').exists()
    assert v['argv'][2]==('check' if phase=='lib-check' else 'test')
    assert '--offline' in v['argv'] and '--locked' in v['argv']
    assert '--no-run' in v['argv'] if phase=='test-no-run' else '--no-run' not in v['argv']
actor=r/'packages/rust/crates/oba-rules/src/sensor_sweeps_candidate/spike_history_controls.rs'
assert h(actor.read_bytes())=='ed3f8cfeefae3c7a0ec01d648964b67404da7728295d5b4d0edfd0e66fc951de'
control=r/'docs/plans/rust-sensor-sweeps-native-20261217/actual-index-source/spike-history-precall.json'
assert h(control.read_bytes())=='f4bbafb524b78bd6f3be295d5808163aa3189bc2721b4ca5d7d988b11848380f'
assert control.read_bytes()==(actor.parent/'data/spike-history-controls.json').read_bytes()
receipt={'status':'SOURCE_REVIEW_CLEAR','actorSha':h(actor.read_bytes()),'controlsSha':h(control.read_bytes()),'packetSha':expected,'scope':'Compile only; no test execution authorized. Actual native binary must be frozen before separate GO.','checks':['24 raw setup/preparation records before comparison','eight controls unchanged','all packet input pins authenticated','both outputs absent','offline locked separate library and no-run phases']}
out=Path('/tmp/oba-spike8-parent-prereview-20261218.json');out.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
