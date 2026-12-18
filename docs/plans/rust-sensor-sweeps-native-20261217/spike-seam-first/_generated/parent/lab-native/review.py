from pathlib import Path
import json,hashlib,stat,importlib.util,os
b=Path('/tmp/oba-sensor-spike-seam-laboratory1-native-tests-precall-20261218');compiled=Path('/tmp/oba-sensor-spike-seam-laboratory1-verification-precall-20261218/test-no-run/first')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(compiled/'stdout')=='6afe8e9aa880966766a80243e20bf88d21d441339fdaf7e3a30fa559ca0e65a9'
rows=[json.loads(x) for x in (compiled/'stdout').read_text().splitlines() if x.strip()];art=[r for r in rows if r['reason']=='compiler-artifact'];executables=[r for r in art if r.get('executable')]
assert len(art)==55 and len(executables)==1 and executables[0]['profile']['test']
assert rows[-1]=={'reason':'build-finished','success':True}
assert not any(r['message']['level']=='error' for r in rows if r['reason']=='compiler-message')
assert json.loads((compiled/'exit.json').read_bytes())=={'exitCode':0}
assert all(json.loads((compiled/'post-custody.json').read_bytes()).values())
assert sha(b/'launch-before.json')=='dfefc79b53ddd9b4755667e2f5e23f2b748edef4199cf8b30a6cac6e275507f0'
plan=json.loads((b/'launch-before.json').read_bytes())
for rel,digest in plan['pins'].items():assert sha(b/rel)==digest,rel
rt=json.loads((b/'binary-runtime.json').read_bytes())
assert Path(executables[0]['executable'])==Path(rt['emitted']['path'])
for key in ('emitted','executionCopy'):
 r=rt[key];p=Path(r['path']);assert sha(p)==r['sha256']=='2cd7065bdb71a5b8b2afeaaebf7a934d67cb50936671823730430a5a116d36b3'
 assert p.stat().st_size==r['bytes']==24401832 and stat.S_IMODE(p.stat().st_mode)==r['mode']==0o755
for r in rt['systemMetadata']+[r['file'] for r in rt['filesystemLibraries'] if r['file'] is not None]:
 p=Path(r['path']);assert sha(p)==r['sha256'] and p.stat().st_size==r['bytes'] and stat.S_IMODE(p.stat().st_mode)==r['mode']
assert list(os.uname())==rt['platform']
spec=importlib.util.spec_from_file_location('pure_custody',b/'custody.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
for name,fn in [('source',m.source),('dependency',m.dependencies),('protected',m.protected)]:assert fn()==json.loads((b/(name+'-inputs.json')).read_bytes())
assert m.runtime_inventory(json.loads((b/'compile-runtime-description.json').read_bytes()))==json.loads((b/'runtime-inputs.json').read_bytes())
assert len(plan['steps'])==1
step=plan['steps'][0];assert step['argv']==[rt['executionCopy']['path'],'--exact',step['testName'],'--nocapture','--test-threads=1']
controls=json.loads((b/'controls.json').read_bytes())['controls'];assert len(controls)==27
assert step['expectedCasePhases']==[[r['id'],phase] for r in controls for phase in (('frame','column','seam') if r['route']=='prepare-numpy' else ('frame','absolute','gaps','seam'))]
assert not (b/'first').exists() and not list(Path(plan['environment']['TMPDIR']).iterdir())
receipt={'scope':'Independent actual test compilation and native27 precall custody; no scientific call','testExecutables':1,'binarySha256':rt['emitted']['sha256'],'binaryBytes':24401832,'controls':27,'rawRecordsExpected':94,'sourceDependenciesRuntimeProtectedAndBinaryPinsMatch':True,'nativeCalls':0}
Path('/tmp/oba-spike-seam-lab-native-parent-prereview-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
