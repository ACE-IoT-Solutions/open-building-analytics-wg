"""Independent frozen native-test packet and physical source/runtime prereview only."""
import hashlib,json,os,stat
from pathlib import Path
base=Path('/tmp/oba-sensor-numeric-diff-native-tests-precall-20261218')
root=Path('/tmp/oba-oa1-contract-draft-20261216')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def file(row,relative=Path('/')):
    p=relative/row['path']
    assert p.is_file() and sha(p)==row['sha256'] and p.stat().st_size==row['bytes']
    assert stat.S_IMODE(p.stat().st_mode)==row['mode']
def tree(path,inv):
    assert {p.relative_to(path).as_posix() for p in path.rglob('*') if p.is_file()}=={r['path'] for r in inv['files']}
    for row in inv['files']:file(row,path)
    actual={str(p.relative_to(path)):{'target':os.readlink(p),'resolved':str(p.resolve())} for p in path.rglob('*') if p.is_symlink()}
    assert actual==inv['links']
assert sha(base/'launch-before.json')=='17293c0f1323b46d7a6e297c95b6499993f5f5e62a8184c8557aa91322d8e39a'
plan=json.loads((base/'launch-before.json').read_bytes())
for rel,pin in plan['pins'].items():assert sha(base/rel)==pin
assert not (base/'first').exists()
src=json.loads((base/'source-inputs.json').read_bytes())
for row in src['files']:file(row,root)
for rel in src['absentOptionalPaths']:assert not (root/rel).exists()
crate=root/'packages/rust/crates/oba-rules'
assert {p.relative_to(root).as_posix() for p in crate.rglob('*') if p.is_file()}=={r['path'] for r in src['files'] if r['path'].startswith('packages/rust/crates/oba-rules/')}
deps=json.loads((base/'dependency-inputs.json').read_bytes())
for p in deps['packages']:tree(Path(p['root']),{'files':p['members'],'links':p['links']})
run=json.loads((base/'runtime-inputs.json').read_bytes())
for row in run['files']:file(row)
for path,inv in run['directories'].items():tree(Path(path),inv)
for rel,row in run['optionalConfiguration'].items():
    if row is None:assert not Path(rel).is_file()
    else:file(row)
protected=json.loads((base/'protected-inputs.json').read_bytes())
for path,inv in protected.items():tree(root/path,inv)
binary=json.loads((base/'binary-runtime.json').read_bytes())
for row in [binary['emitted'],binary['executionCopy'],*binary['tools'],*binary['systemMetadata']]:file(row)
assert binary['emitted']['sha256']==binary['executionCopy']['sha256']=='c3e65efa784dbf68efb7277128cd89560842b6a5c1add4acfe54e2ad8f27eeca'
assert list(os.uname())==binary['platform']
assert sha(base/'otool-L.stdout')==binary['staticDependencyOutputSha256']
for row in binary['filesystemLibraries']:
    if row['file'] is not None:file(row['file'])
assert len(plan['steps'])==2 and [len(s['expectedIds']) for s in plan['steps']]==[23,6]
for step in plan['steps']:
    assert step['argv']==[binary['executionCopy']['path'],'--exact',step['testName'],'--nocapture','--test-threads=1']
    assert step['startOnlyIfAllPreviousStepsSucceeded'] is True
tmp=Path(plan['environment']['TMPDIR']);assert tmp.is_dir() and not tmp.is_symlink() and not any(tmp.iterdir()) and tmp.stat().st_uid==os.getuid()
receipt={'scope':'Independent complete frozen input/physical byte prereview, no binary or scientific calls','pins':len(plan['pins']),'sourceFiles':len(src['files']),'dependencyPackages':len(deps['packages']),'dependencyFiles':sum(len(p['members']) for p in deps['packages']),'runtimeFiles':len(run['files']),'protectedTrees':len(protected),'binarySha256':binary['executionCopy']['sha256'],'steps':[23,6],'exactSerialTests':True,'outputAbsent':True}
with Path('/tmp/oba-sensor-numeric-diff-native-test-parent-prereview-20261218/receipt.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(receipt))
