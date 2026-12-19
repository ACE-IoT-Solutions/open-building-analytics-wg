import hashlib,importlib.util,json,os,stat
from pathlib import Path
base=Path('/tmp/oba-sensor-fingerprint24-native-tests-precall-20261218')
raw=(base/'MANIFEST.json').read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)=='4d0363faeafe72dce5829e58e7df04000799d6949166d6f25e5bf2d020e1df43'
manifest=json.loads(raw)
rows=manifest['files']
if isinstance(rows,dict):rows=[dict(path=k,**v) for k,v in rows.items()]
for row in rows:
 p=base/row['path'];b=p.read_bytes();assert len(b)==row['bytes'] and sha(b)==row['sha256'];assert stat.S_IMODE(p.stat().st_mode)==row['mode']
freeze=json.loads((base/'launch-before.json').read_bytes())
assert sha((base/'launch-before.json').read_bytes())=='5359bc3e5da4a7ccb7fe708c9147cc49ef99afcef104eb4173a9313e40a1d2e4'
for name,pin in freeze['pins'].items():assert sha((base/name).read_bytes())==pin
spec=importlib.util.spec_from_file_location('root_native24_custody',base/'custody.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
checks=[('source-inputs.json',m.source),('dependency-inputs.json',m.dependencies),('protected-inputs.json',m.protected),('independent-inputs.json',m.independent_inputs),('historical-artifacts.json',m.historical_artifacts)]
for name,fn in checks:assert fn()==json.loads((base/name).read_bytes()),name
description=json.loads((base/'compile-runtime-description.json').read_bytes())
assert m.runtime_inventory(description)==json.loads((base/'runtime-inputs.json').read_bytes())
binary=json.loads((base/'binary-runtime.json').read_bytes())
def match(pin):return m.file_entry(Path(pin['path']))==pin
assert match(binary['emitted']) and match(binary['executionCopy'])
assert all(match(p) for p in binary['systemMetadata'])
assert all(p['file'] is None or match(p['file']) for p in binary['filesystemLibraries'])
assert list(os.uname())==binary['platform']
assert all(match(p) for p in freeze['compilerPrerequisites'])
assert not (base/'first').exists() and not list((base/'tmp').iterdir())
step=freeze['steps'][0];assert len(freeze['steps'])==1 and len(step['expectedCasePhases'])==260
assert step['argv']==[binary['executionCopy']['path'],'--exact','sensor_sweeps_candidate::parameters::fingerprint_controls::corrected_twenty_four_raw_before_compare','--nocapture','--test-threads=1']
receipt={'result':'PASS_NATIVE24_BOUND_ACTUAL_BINARY_AND_ALL_PRECONDITIONS','manifestSha256':sha(raw),'packetMembers':len(rows),'pins':len(freeze['pins']),'guardsReviewed':13,'cases':24,'rawPhases':260,'binarySha256':binary['executionCopy']['sha256'],'nativeCalls':0,'go':'Await independent peer before sole actual invocation'}
Path('/tmp/oba-sensor-fingerprint24-native-parent-prereview-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
