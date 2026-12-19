import ast,collections,hashlib,json,os,pathlib,stat,subprocess
P=pathlib.Path('/tmp/oba-sensor-fingerprint24-native-tests-precall-20261218');O=pathlib.Path('/tmp/oba-sensor-fingerprint24-native-source-peer-20261218');R=pathlib.Path('/tmp/oba-oa1-contract-draft-20261216')
sha=lambda b:hashlib.sha256(b).hexdigest();obj=lambda f:json.loads(f.read_bytes())
checks=collections.Counter()
def pin(row,root=None):
 p=(root/row['path']) if root else pathlib.Path(row['path']);assert p.is_file()
 b=p.read_bytes();assert len(b)==row['bytes'] and sha(b)==row['sha256'] and stat.S_IMODE(p.stat().st_mode)==row['mode'],str(p)
 checks['filePins']+=1;return p
assert sha((P/'MANIFEST.json').read_bytes())=='4d0363faeafe72dce5829e58e7df04000799d6949166d6f25e5bf2d020e1df43'
manifest=obj(P/'MANIFEST.json');names=[]
for row in manifest['files']:
 assert not pathlib.PurePosixPath(row['path']).is_absolute() and '..' not in pathlib.PurePosixPath(row['path']).parts
 pin(row,P);names.append(row['path'])
assert len(names)==len(set(names))
launch=obj(P/'launch-before.json');assert len(launch['pins'])==20
for name,digest in launch['pins'].items():assert sha((P/name).read_bytes())==digest
for row in launch['compilerPrerequisites']:pin(row)
assert launch['compilerPrerequisites']==obj(P/'compiler-prerequisites.json')['files']
source=obj(P/'source-inputs.json')
for row in source['files']:pin(row,R)
for name in source['absentOptionalPaths']:assert not (R/name).is_file()
crate=R/'packages/rust/crates/oba-rules';assert {str(p.relative_to(R)) for p in crate.rglob('*') if p.is_file()}=={v['path'] for v in source['files'] if v['path'].startswith('packages/rust/crates/oba-rules/')}
deps=obj(P/'dependency-inputs.json')
for package in deps['packages']:
 root=pathlib.Path(package['root'])
 for row in package['members']:pin(row,root)
 assert {str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()}=={v['path'] for v in package['members']}
 for name,v in package['links'].items():p=root/name;assert p.is_symlink() and os.readlink(p)==v['target'] and str(p.resolve())==v['resolved']
for name in deps['notCachedLockPackages']:assert not list(pathlib.Path('/tmp/oba-fc06-cargo-cache/registry/src').glob('*/'+name))
run=obj(P/'runtime-inputs.json')
for row in run['files']:pin(row)
for name,d in run['directories'].items():
 root=pathlib.Path(name)
 for row in d['files']:pin(row,root)
 assert {str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()}=={v['path'] for v in d['files']}
 for name,v in d['links'].items():p=root/name;assert p.is_symlink() and os.readlink(p)==v['target'] and str(p.resolve())==v['resolved']
for name,row in run['optionalConfiguration'].items():
 if row is None:assert not pathlib.Path(name).is_file()
 else:pin(row)
protected=obj(P/'protected-inputs.json')
for name,d in protected.items():
 root=R/name
 for row in d['files']:pin(row,root)
 assert {str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()}=={v['path'] for v in d['files']}
 for rel,v in d['links'].items():p=root/rel;assert p.is_symlink() and os.readlink(p)==v['target'] and str(p.resolve())==v['resolved']
independent=obj(P/'independent-inputs.json')
for row in independent['files']:pin(row)
assert len(independent['membership'])==24 and len(independent['retained98Membership'])==98 and len(independent['retainedSPIKEMembership'])==26
for row in obj(P/'historical-artifacts.json')['files']:pin(row)
binary=obj(P/'binary-runtime.json')
for k in ['emitted','executionCopy']:pin(binary[k]);assert not pathlib.Path(binary[k]['path']).is_symlink()
assert binary['emitted']['sha256']==binary['executionCopy']['sha256']=='6e4042ac829244190fa90c7b8ef9e7435d5c158072ae197fbe40cbbeb8d6e7ca'
assert binary['emitted']['bytes']==binary['executionCopy']['bytes']==28448216
assert binary['emitted']['mode']==binary['executionCopy']['mode']==0o755
assert pathlib.Path(binary['emitted']['path']).read_bytes()==pathlib.Path(binary['executionCopy']['path']).read_bytes()
for row in binary['systemMetadata']:pin(row)
for row in binary['filesystemLibraries']:
 if row['file'] is not None:pin(row['file'])
assert list(os.uname())==binary['platform']
first=P/'first';assert not first.exists() and not first.is_symlink()
tmp=pathlib.Path(launch['environment']['TMPDIR']);assert tmp.resolve()==(P/'tmp').resolve() and tmp.is_dir() and not tmp.is_symlink() and not list(tmp.iterdir()) and tmp.stat().st_uid==os.getuid()
assert len(launch['steps'])==1
step=launch['steps'][0];name='sensor_sweeps_candidate::parameters::fingerprint_controls::corrected_twenty_four_raw_before_compare'
assert step['testName']==name and step['argv']==[binary['executionCopy']['path'],'--exact',name,'--nocapture','--test-threads=1']
assert launch['launchCommand'][1:4]==['-I','-S','-B']
fixture=pathlib.Path(launch['environment']['OBA_SENSOR_FINGERPRINT24_ROOT']);fm=obj(fixture/'MANIFEST.json');assert len(fm['cases'])==24 and fm['expectedRawRecords']==260
expected=[]
for case in fm['cases']:
 for f in ['request','expected']:pin(case['files'][f])
 expected += [[case['caseId'],phase] for phase in case['phases']]
assert step['expectedCasePhases']==expected and len(expected)==260 and len({p[0] for p in expected})==24
assert fm==obj(P/'controls-membership.json')
compiler=pathlib.Path('/tmp/oba-sensor-fingerprint24-verification-precall-20261218');comp=[]
for phase in ['lib-check','test-no-run']:
 f=compiler/phase/'first';assert obj(f/'exit.json')['exitCode']==0
 guard=obj(f/'post-custody.json');assert len(guard)==7 and all(guard.values())
 rows=[json.loads(line) for line in (f/'stdout').read_text().splitlines() if line.strip()]
 artifacts=[v for v in rows if v.get('reason')=='compiler-artifact'];executables=[v['executable'] for v in artifacts if v.get('executable')]
 assert all(v['success'] for v in rows if v.get('reason')=='build-finished')
 comp.append({'phase':phase,'artifacts':len(artifacts),'executables':executables,'warnings':sum(v.get('reason')=='compiler-message' and v['message']['level']=='warning' for v in rows),'errors':sum(v.get('reason')=='compiler-message' and v['message']['level']=='error' for v in rows)})
assert comp[1]['artifacts']==55 and comp[1]['executables']==[binary['emitted']['path']] and comp[1]['warnings']==70 and comp[1]['errors']==0
old='ee1e5035753a641cf6cbf4ee878dd9cf5e2bfec9';ref='52f159fc15071738b0f0cfca5eeae7f4f2adb11a';path='packages/rust/crates/oba-rules/src/sensor_sweeps_candidate/parameters.rs'
a=subprocess.check_output(['git','show',old+':'+path],cwd=R);b=subprocess.check_output(['git','show',ref+':'+path],cwd=R)
assert b.replace(b'\n#[cfg(test)]\n#[path = "fingerprint_controls.rs"]\nmod fingerprint_controls;\n',b'')==a
assert (R/path).read_bytes()==b
# Statically enumerate the actual guard keys; no runner/custody helper imported.
tree=ast.parse((P/'run_reviewed.py').read_text());keys=[]
for n in ast.walk(tree):
 if isinstance(n,ast.FunctionDef) and n.name=='guards':
  result=next(x for x in n.body if isinstance(x,ast.Return)).value;keys=[x.value for x in result.keys]
assert len(keys)==13 and len(set(keys))==13
receipt={'scope':'Source/metadata read-only; no compiler/native/version/list/candidate/Source calls','manifestSha256':sha((P/'MANIFEST.json').read_bytes()),'packetMembers':len(names),'launchPins':20,'currentGuardNames':keys,'guardCount':13,'checkedFilePins':checks['filePins'],'sourceFiles':len(source['files']),'dependencyPackages':len(deps['packages']),'dependencyFiles':sum(len(v['members']) for v in deps['packages']),'independentFiles':len(independent['files']),'focusedCases':24,'expectedRawPhases':260,'binarySha256':binary['executionCopy']['sha256'],'binaryBytes':28448216,'binaryMode':493,'compilerEvidence':comp,'historicalArtifactsHeld':len(obj(P/'historical-artifacts.json')['files']),'outputAbsent':True,'tmpEmptyOwned':True,'productionInverseExact':True,'sourceRef':ref,'verdict':'BOUNDED_SOURCE_CLEAR_ACTUAL_FRESH_BINARY_ONCE_ONLY_PREPARATION','noExecutionAuthorizationOrConformanceCredit':True}
(O/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
