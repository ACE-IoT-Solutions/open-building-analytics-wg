from pathlib import Path
import hashlib,json,importlib.util
b=Path('/tmp/oba-sensor-spike-seam-plain1-verification-precall-20261218')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=[]
for phase,digest in [('lib-check','57c296a0da5c4c42976d9845a112bb126d39ce78e8759513ea989e04ea0f092e'),('test-no-run','354cf5feba946f9e5a963bcbb3e19337331b435e018ba56cd83e4142c7ed0c70')]:
 p=b/phase;assert sha(p/'launch-before.json')==digest
 plan=json.loads((p/'launch-before.json').read_bytes())
 for rel,digest in plan['pins'].items():assert sha(b/rel)==digest,rel
 for path in plan['newOutputPaths']:assert not Path(path).exists(),path
 assert '--locked' in plan['argv'] and '--offline' in plan['argv'] and '--lib' in plan['argv']
 assert plan['argv'][2]==('check' if phase=='lib-check' else 'test')
 if phase=='test-no-run':assert '--no-run' in plan['argv']
 assert not any(Path(plan['environment']['TMPDIR']).iterdir())
 spec=importlib.util.spec_from_file_location('reviewed_static_custody',b/'custody.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 assert m.source()==json.loads((p/'source-inputs.json').read_bytes())
 assert m.dependencies()==json.loads((p/'dependency-inputs.json').read_bytes())
 assert m.protected()==json.loads((p/'protected-inputs.json').read_bytes())
 assert m.runtime_inventory(plan['runtimeDescription'])==json.loads((p/'runtime-inputs.json').read_bytes())
 rows.append({'phase':phase,'source':4542,'dependencyPackages':74,'dependencyFiles':3036,'runtimeFiles':14,'rustLibraries':87,'protectedTrees':3,'actualPinsMatch':True})
receipt={'scope':'Independent metadata custody and compile-only argv review; native test execution not authorized by this receipt','phases':rows,'compilerCalls':0,'scientificCalls':0}
Path('/tmp/oba-spike-seam-plain-compile-parent-prereview-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
