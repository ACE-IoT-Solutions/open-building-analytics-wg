import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
b=Path(__file__).parent;s=b/'source';rule_ids=['openfdd.cw-apr-1','openfdd.cw-fan-1','openfdd.cw-opt-1','unknown'];files=['rules/openfdd/'+r.removeprefix('openfdd.')+'/card.yaml' for r in rule_ids[:3]]+['spec/evaluation-profiles/_generated/cw3-primary-v1.json','spec/evaluation-profiles/registry.json']
# Frozen historical NIM physical files; never calculate detector expectations.
repo=Path('/tmp/oba-oa1-contract-draft-20261216');before={name:subprocess.check_output(['git','show','5ca4b07c:docs/evidence/cw3-qualified-postimages-20261217/_generated/before/'+name],cwd=repo) for name in files}
plan={'scope':'CURRENT actual installed own-bundle and extracted-crate physical NIM fixtures; not new wheel/crate release variants','rules':rule_ids,'expected':{'code':'profile_unavailable','path':''},'pythonControls':4,'rustControls':8,'scientificCalls':0,'nimPreimages':{k:hashlib.sha256(v).hexdigest() for k,v in before.items()}}
(b/'physical-current-guards-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
# Python process uses the installed package's actual fixed default gate.
pyscript=b/'python-nim-default-guards.py';pyscript.write_text('''import json,sys
from pathlib import Path
import open_building_analytics.condenser_water as api
base=Path(sys.argv[1]);module=Path(api.__file__).resolve().parent
assert 'site-packages' in str(module)
class Poison:
 def __str__(self):raise AssertionError('payload conversion')
 def __bytes__(self):raise AssertionError('payload bytes')
 def __iter__(self):raise AssertionError('payload iteration')
rows=[]
for rule in ['openfdd.cw-apr-1','openfdd.cw-fan-1','openfdd.cw-opt-1','unknown']:
 try:api.evaluate_exact(rule,Poison());raise AssertionError('NIM accepted')
 except api.CondenserWaterError as error:
  actual=error.wire(rule);rows.append(actual)
  (base/'python-nim-actuals.json').write_text(json.dumps(rows,indent=2)+'\\n')
  assert actual['error']['code']=='profile_unavailable' and actual['error']['path']==''
print('PASS installed physical NIM4')
''')
module=next((b/'python-sdk/venv/lib').glob('python*/site-packages/open_building_analytics/condenser_water'));bundle=module/'bundle';original={name:(bundle/name).read_bytes() for name in files}
try:
 for name,raw in before.items():(bundle/name).write_bytes(raw)
 with (b/'python-nim-default-guards-first.log').open('wb') as log:p=subprocess.run([str(b/'python-sdk/venv/bin/python'),'-I',str(pyscript),str(b)],cwd=b,stdout=log,stderr=subprocess.STDOUT)
 assert p.returncode==0,p.returncode
finally:
 for name,raw in original.items():(bundle/name).write_bytes(raw)
assert all((bundle/k).read_bytes()==v for k,v in original.items())
# Materialize the current extracted artifact before its exact metadata-only delta.
root=b/'rust-nim-physical';shutil.copytree(b/'rust-sdk/oba-rules-0.1.0',root,ignore=shutil.ignore_patterns('target'))
for name,raw in before.items():(root/'bundle'/name).write_bytes(raw)
manifest=root/'bundle/manifest.json';old_manifest=manifest.read_bytes();values=json.loads(old_manifest)
changed=[]
for row in values['files']:
 if row['source'] in before:
  old=row['sha256'];row['sha256']=hashlib.sha256(before[row['source']]).hexdigest();changed.append({'path':row['path'],'beforeSha256':old,'afterSha256':row['sha256']})
assert len(changed)==5
manifest.write_text(json.dumps(values,indent=2)+'\n');(b/'rust-nim-bundle-manifest-before.json').write_bytes(old_manifest);(b/'rust-nim-physical-delta.json').write_text(json.dumps(changed,indent=2)+'\n')
consumer=b/'rust-nim-consumer';shutil.copytree(b/'core-consumer',consumer)
p=consumer/'Cargo.toml';p.write_text(p.read_text().replace('../rust-sdk/oba-rules-0.1.0','../rust-nim-physical'))
env=dict(os.environ,CARGO_HOME='/tmp/oba-fc06-cargo-cache',CARGO_TARGET_DIR=str(b/'guard-target'),CARGO_BUILD_JOBS='2',CARGO_INCREMENTAL='0')
with (b/'rust-nim-extracted-build-first.log').open('wb') as log:p=subprocess.run(['cargo','+1.85.0','build','--offline','--locked'],cwd=consumer,env=env,stdout=log,stderr=subprocess.STDOUT)
assert p.returncode==0,p.returncode
exe=b/'used-rust-nim-consumer';shutil.copy2(b/'guard-target/debug/cw-primary-current-consumer',exe);poison=b/'poison.bin';poison.write_bytes(b'\xff{notJSON');rows=[]
for rule in rule_ids:
 for value in ['--preflight',str(poison)]:
  p=subprocess.run([str(exe),rule,value],capture_output=True);rows.append({'ruleId':rule,'argument':value,'exitCode':p.returncode,'stdout':p.stdout.decode(),'stderr':p.stderr.decode()});(b/'rust-nim-actuals.json').write_text(json.dumps(rows,indent=2)+'\n');actual=json.loads(p.stdout)
  assert p.returncode==0 and actual['error']['code']=='profile_unavailable' and actual['error']['path']=='',actual
(b/'physical-current-guards-receipt.json').write_text(json.dumps({'pythonNim':4,'rustNim':8,'rustBinarySha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'positivePythonBundleRestoredByteExact':True,'noScientificEvaluation':True},indent=2)+'\n');print('PASS current installedNIM4/extractedNIM8')
