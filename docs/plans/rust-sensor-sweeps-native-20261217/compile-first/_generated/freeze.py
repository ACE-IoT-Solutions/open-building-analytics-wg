from pathlib import Path
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tomllib

ROOT = Path('/tmp/oba-oa1-contract-draft-20261216')
OUT = Path(__file__).parent
CACHE = Path('/tmp/oba-fc06-cargo-cache')


def entry(path, root=None):
    data = path.read_bytes()
    return dict(path=str(path.relative_to(root)) if root else str(path),
                sha256=hashlib.sha256(data).hexdigest(), bytes=len(data),
                mode=stat.S_IMODE(path.stat().st_mode))


def write(name, value):
    path = OUT / name
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2) + '\n')


assert sys.version_info[:2] == (3, 13)
free = shutil.disk_usage(ROOT).free
assert free >= 3 * 1024**3
rustup = Path(shutil.which('rustup'))
cargo = Path(shutil.which('cargo'))
rustc_binary = Path(subprocess.check_output(
    [str(rustup), 'which', '--toolchain', '1.85.0', 'rustc'], text=True).strip())
cargo_binary = Path(subprocess.check_output(
    [str(rustup), 'which', '--toolchain', '1.85.0', 'cargo'], text=True).strip())
head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
crate = ROOT / 'packages/rust/crates/oba-rules'
source = []
for path in sorted(crate.rglob('*')):
    if path.is_file():
        assert not path.is_symlink(), path
        source.append(entry(path, ROOT))
for name in ['Cargo.toml', 'Cargo.lock', '.cargo/config', '.cargo/config.toml',
             'rust-toolchain', 'rust-toolchain.toml']:
    path = ROOT / name
    if path.is_file():
        source.append(entry(path, ROOT))
for path in sorted((ROOT / 'packages/rust').rglob('Cargo.toml')):
    if not str(path).startswith(str(crate) + os.sep):
        source.append(entry(path, ROOT))
assert len({item['path'] for item in source}) == len(source)
write('source-inputs.json', dict(root=str(ROOT), head=head, files=source))
dependencies, missing = [], []
lock = tomllib.loads((ROOT / 'Cargo.lock').read_text())
for package in lock['package']:
    if not package.get('source', '').startswith('registry+'):
        continue
    roots = list((CACHE / 'registry/src').glob(
        '*/' + package['name'] + '-' + package['version']))
    if not roots:
        missing.append(package['name'] + '-' + package['version'])
        continue
    assert len(roots) == 1
    root = roots[0]
    dependencies.append(dict(name=package['name'], version=package['version'],
                             root=str(root), checksum=package['checksum'],
                             members=[entry(p, root) for p in sorted(root.rglob('*'))
                                      if p.is_file()]))
write('dependency-inputs.json', dict(packages=dependencies, notCachedLockPackages=missing))
write('runtime.json', dict(
    binaries=[entry(rustc_binary), entry(cargo_binary), entry(rustup.resolve()),
              entry(Path(sys.executable).resolve())],
    rustcVersion=subprocess.check_output([str(rustc_binary), '-Vv'], text=True),
    cargoVersion=subprocess.check_output([str(cargo_binary), '-V'], text=True),
    interpreter=sys.version,
    inherited={key: os.environ.get(key) for key in
               ['RUSTFLAGS', 'CARGO_ENCODED_RUSTFLAGS', 'SDKROOT',
                'MACOSX_DEPLOYMENT_TARGET', 'CC', 'CXX', 'RUSTUP_HOME']}))
target = Path('/tmp/oba-sensor-rust-compile-target-20261218')
assert not target.exists()
write('launch-before.json', dict(
    scope='ONE FIRST compile-only check; no test/kernel/control/CLI/scientific execution',
    cwd=str(ROOT), sourceHead=head, freeBytes=free,
    argv=[str(cargo), '+1.85.0', 'check', '--locked', '--offline', '-p', 'oba-rules',
          '--lib', '--features', 'sensor-sweeps-private'],
    environmentOverrides=dict(CARGO_HOME=str(CACHE), CARGO_TARGET_DIR=str(target),
                              CARGO_INCREMENTAL='0', CARGO_BUILD_JOBS='1',
                              RUSTC_WRAPPER='', RUSTC_WORKSPACE_WRAPPER=''),
    files=[entry(OUT / name, OUT) for name in
           ['source-inputs.json', 'dependency-inputs.json', 'runtime.json', 'freeze.py', 'launch.py']],
    protectedUniqueUntracked=['docs/evidence/cw3-primary-native-private-20261217/_generated/rust-asof-first',
                             'docs/evidence/cw3-primary-native-private-20261217/_generated/rust-typed-raw-first',
                             'docs/plans/cw3-public-profile-proposal-20261217/metadata-proposal'],
    rootCurrentReference='02363a43d; not modified or claimed as this private compile context'))
print(json.dumps(dict(head=head, sourceFiles=len(source), dependencyPackages=len(dependencies),
                      missingLockPackages=missing, launch=entry(OUT / 'launch-before.json'))))
