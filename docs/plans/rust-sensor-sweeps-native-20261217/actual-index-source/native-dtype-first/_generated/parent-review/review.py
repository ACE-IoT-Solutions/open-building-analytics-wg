"""Independent data-only compile preflight; no compiler or scientific imports/calls."""
from pathlib import Path
import hashlib,json,os,stat,tomllib
base=Path('/tmp/oba-sensor-numeric-diff-native-verification-precall-20261218')
root=Path('/tmp/oba-oa1-contract-draft-20261216')
out=Path('/tmp/oba-sensor-numeric-diff-native-parent-prereview-20261218')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(row,base=Path('/')):
    p=base/row['path']
    assert p.is_file() and sha(p)==row['sha256'] and p.stat().st_size==row['bytes'],str(p)
    assert stat.S_IMODE(p.stat().st_mode)==row['mode'],str(p)
def links(path):return {str(p.relative_to(path)):{'target':os.readlink(p),'resolved':str(p.resolve())} for p in sorted(path.rglob('*')) if p.is_symlink()}
summary=[]
for name,digest in [('lib-check','092899d2f0764d0ac676f8c4fff166e17e02dd929ebaacd51c01cef67df9cd8e'),('test-no-run','bff1a1a0eb28a6c2c6db9339571a384bad836bf8405293d118c8828a85893242')]:
    folder=base/name;assert sha(folder/'launch-before.json')==digest
    plan=json.loads((folder/'launch-before.json').read_bytes())
    for rel,pin in plan['pins'].items():assert sha(base/rel)==pin,rel
    assert not (folder/'first').exists()
    for path in plan['newOutputPaths']:assert not Path(path).exists(),path
    tmp=Path(plan['environment']['TMPDIR']);assert tmp.is_dir() and not tmp.is_symlink() and not any(tmp.iterdir()) and tmp.stat().st_uid==os.getuid()
    assert plan['argv'][2]==('check' if name=='lib-check' else 'test')
    assert '--offline' in plan['argv'] and '--locked' in plan['argv'] and '--lib' in plan['argv']
    assert '--' not in plan['argv']
    if name=='test-no-run':assert '--no-run' in plan['argv']
    src=json.loads((folder/'source-inputs.json').read_bytes())
    for row in src['files']:check(row,root)
    for path in src['absentOptionalPaths']:assert not (root/path).exists()
    crate=root/'packages/rust/crates/oba-rules'
    actual={p.relative_to(root).as_posix() for p in crate.rglob('*') if p.is_file()}
    for rel in ('Cargo.toml','Cargo.lock','.cargo/config','.cargo/config.toml','rust-toolchain','rust-toolchain.toml'):
        if (root/rel).is_file():actual.add(rel)
    actual.update(p.relative_to(root).as_posix() for p in (root/'packages/rust').rglob('Cargo.toml') if not p.is_relative_to(crate))
    assert actual=={r['path'] for r in src['files']}
    deps=json.loads((folder/'dependency-inputs.json').read_bytes());assert deps['notCachedLockPackages']==[]
    lock=tomllib.loads((root/'Cargo.lock').read_text())
    expected={(p['name'],p['version'],p['checksum']) for p in lock['package'] if p.get('source','').startswith('registry+')}
    assert {(p['name'],p['version'],p['checksum']) for p in deps['packages']}==expected
    count=0
    for package in deps['packages']:
        p=Path(package['root'])
        assert {f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}=={r['path'] for r in package['members']}
        assert links(p)==package['links']
        for row in package['members']:check(row,p);count+=1
    runtime=json.loads((folder/'runtime-inputs.json').read_bytes())
    for row in runtime['files']:check(row)
    runtime_count=0
    for rel,inv in runtime['directories'].items():
        p=Path(rel);assert {f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}=={r['path'] for r in inv['files']}
        assert links(p)==inv['links']
        for row in inv['files']:check(row,p);runtime_count+=1
    for rel,row in runtime['optionalConfiguration'].items():
        if row is None:assert not Path(rel).is_file()
        else:check(row)
    protected=json.loads((folder/'protected-inputs.json').read_bytes())
    for rel,inv in protected.items():
        p=root/rel
        assert {f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}=={r['path'] for r in inv['files']}
        assert links(p)==inv['links']
        for row in inv['files']:check(row,p)
    summary.append(dict(phase=name,sourceFiles=len(src['files']),dependencyPackages=len(deps['packages']),dependencyFiles=count,runtimeFiles=len(runtime['files']),rustLibraryFiles=runtime_count,protectedTrees=len(protected),tmpDirectoryOwnedEmpty=True,outputAbsent=True))
receipt={'scope':'Independent full saved-input and physical-byte compile preflight only','phases':summary,'compilerOrScientificCalls':0,'testExecutionAuthorized':False}
with (out/'receipt.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(receipt))
