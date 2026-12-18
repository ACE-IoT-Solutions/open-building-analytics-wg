from pathlib import Path
import json,hashlib,stat,importlib.util,os
b=Path('/tmp/oba-sensor-spike-seam-plain1-native-tests-precall-20261218');compiled=Path('/tmp/oba-sensor-spike-seam-plain1-verification-precall-20261218/test-no-run/first')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(compiled/'stdout')=='a355bb5494a29fc3e0cf0df5c27a4bf2724aba5acb2437c03d7a730b022cb81f'
rows=[json.loads(x) for x in (compiled/'stdout').read_text().splitlines() if x.strip()];art=[r for r in rows if r['reason']=='compiler-artifact'];executables=[r for r in art if r.get('executable')]
assert len(art)==55 and len(executables)==1 and executables[0]['profile']['test']
assert rows[-1]=={'reason':'build-finished','success':True}
assert not any(r['message']['level']=='error' for r in rows if r['reason']=='compiler-message')
assert json.loads((compiled/'exit.json').read_bytes())=={'exitCode':0}
assert all(json.loads((compiled/'post-custody.json').read_bytes()).values())
assert sha(b/'launch-before.json')=='2f9b1e3bd012ae222e680a9e5e150b19475fca6314fc2cd822700845402e3772'
plan=json.loads((b/'launch-before.json').read_bytes())
for rel,digest in plan['pins'].items():assert sha(b/rel)==digest,rel
rt=json.loads((b/'binary-runtime.json').read_bytes())
assert Path(executables[0]['executable'])==Path(rt['emitted']['path'])
for key in ('emitted','executionCopy'):
 r=rt[key];p=Path(r['path']);assert sha(p)==r['sha256']=='2dce7cc88a18958ff2767eeedff462be14957fb3c1f7ffff4aad98157edb8965'
 assert p.stat().st_size==r['bytes']==24402168 and stat.S_IMODE(p.stat().st_mode)==r['mode']==0o755
for r in rt['systemMetadata']+[r['file'] for r in rt['filesystemLibraries'] if r['file'] is not None]:
 p=Path(r['path']);assert sha(p)==r['sha256'] and p.stat().st_size==r['bytes'] and stat.S_IMODE(p.stat().st_mode)==r['mode']
assert list(os.uname())==rt['platform']
spec=importlib.util.spec_from_file_location('pure_custody',b/'custody.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
for name,fn in [('source',m.source),('dependency',m.dependencies),('protected',m.protected)]:assert fn()==json.loads((b/(name+'-inputs.json')).read_bytes())
assert m.runtime_inventory(json.loads((b/'compile-runtime-description.json').read_bytes()))==json.loads((b/'runtime-inputs.json').read_bytes())
assert len(plan['steps'])==1
step=plan['steps'][0];assert step['argv']==[rt['executionCopy']['path'],'--exact',step['testName'],'--nocapture','--test-threads=1']
controls=json.loads((b/'controls.json').read_bytes())['controls'];assert len(controls)==27
assert step['expectedCasePhases']==[[r['id'],phase] for r in controls for phase in (('translation','frame','column','seam') if r['route']=='prepare-numpy' else ('translation','frame','absolute','gaps','seam'))]
assert not (b/'first').exists() and not list(Path(plan['environment']['TMPDIR']).iterdir())
receipt={'scope':'Independent actual test compilation and native27 precall custody; no scientific call','testExecutables':1,'binarySha256':rt['emitted']['sha256'],'binaryBytes':24402168,'controls':27,'rawRecordsExpected':121,'sourceDependenciesRuntimeProtectedAndBinaryPinsMatch':True,'nativeCalls':0}
Path('/tmp/oba-spike-seam-plain-native-parent-prereview-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
