import hashlib,importlib.util,json,stat,subprocess
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
base=Path('/tmp/oba-sensor-fingerprint24-verification-precall-20261218')
raw=(base/'MANIFEST.json').read_bytes()
assert sha(raw)=='fbf080469dc45dcfe5e58ef0d4997e12e4054b905d96d8538f736c3b6d5beb9a'
for row in json.loads(raw)['files']:
 p=base/row['path'];data=p.read_bytes()
 assert len(data)==row['bytes'] and sha(data)==row['sha256']
 assert stat.S_IMODE(p.stat().st_mode)==row['mode']
spec=importlib.util.spec_from_file_location('root_custody_readonly',base/'custody.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
for phase in ['lib-check','test-no-run']:
 p=base/phase;freeze=json.loads((p/'launch-before.json').read_bytes())
 for name,pin in freeze['pins'].items():assert sha((base/name).read_bytes())==pin
 pairs=[('source-inputs.json',mod.source),('dependency-inputs.json',mod.dependencies),('runtime-inputs.json',lambda:mod.runtime_inventory(freeze['runtimeDescription'])),('protected-inputs.json',mod.protected),('independent-inputs.json',mod.independent_inputs),('historical-artifacts.json',mod.historical_artifacts)]
 for name,fn in pairs:assert fn()==json.loads((p/name).read_bytes()),(phase,name)
 assert all(not Path(n).exists() for n in freeze['newOutputPaths'])
 assert not list(Path(freeze['environment']['TMPDIR']).iterdir())
fixture=Path('/tmp/oba-sensor-fingerprint24-source-precall-20261218')
raw=(fixture/'MANIFEST.json').read_bytes()
assert sha(raw)=='2d4306cab138f11dc16bc475c0067b95543115c907e0437f9a8fde5e3525ed37'
manifest=json.loads(raw);assert len(manifest['cases'])==24
success=escape=0
for row in manifest['cases']:
 for field in ['request','expected']:
  pin=row['files'][field];p=Path(pin['path']);data=p.read_bytes()
  assert sha(data)==pin['sha256'] and len(data)==pin['bytes']
 e=json.loads(Path(row['files']['expected']['path']).read_bytes())
 if e['kind']=='ConfirmationException':escape+=1;continue
 success+=1
 assert json.dumps(e['record'],sort_keys=True)==e['recordJson']
 assert hashlib.sha1(e['recordJson'].encode()).hexdigest()[:12]==e['fingerprint']
 assert json.dumps(dict(e['directSafeEntries']),sort_keys=True)==e['directJson']
assert (success,escape)==(23,1)
repo=Path('/tmp/oba-oa1-contract-draft-20261216')
path='packages/rust/crates/oba-rules/src/sensor_sweeps_candidate/parameters.rs'
old=subprocess.run(['git','show','ee1e5035753a641cf6cbf4ee878dd9cf5e2bfec9:'+path],cwd=repo,check=True,stdout=subprocess.PIPE).stdout
current=(repo/path).read_bytes()
addition=b'\n#[cfg(test)]\n#[path = "fingerprint_controls.rs"]\nmod fingerprint_controls;\n'
assert current.count(addition)==1 and current.replace(addition,b'',1)==old
receipt={'result':'PASS_PREREQUISITES_AND_BOUNDED_ACTOR_SOURCE','manifestSha256':sha((base/'MANIFEST.json').read_bytes()),'phasesReviewed':['lib-check','test-no-run'],'closedGuardsEach':6,'cases':24,'success':23,'confirmationEscape':1,'plannedRawPhases':260,'strictTestLinkInverse':True,'noCompilerOrNativeOrSourceCalls':True,'nativeExecutionGO':False}
Path('/tmp/oba-sensor-fingerprint24-parent-prereview-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
