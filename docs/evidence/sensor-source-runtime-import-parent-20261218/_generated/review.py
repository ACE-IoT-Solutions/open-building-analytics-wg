"""Independent saved/physical review; import no SDK or scientific package."""

import hashlib
import json
from pathlib import Path
import stat

TARGET = Path('/tmp/oba-sensor-native-source-runtime-prototype-first-20261218')
CONSTRUCTION = Path('/tmp/oba-sensor-native-source-runtime-construction-observer-first-20261218')
OBSERVER = Path('/tmp/oba-sensor-native-source-runtime-import-observer-corrected1-20261218')
PHASE = TARGET / 'import-preflight-environment-corrected1'
SOURCE = Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg/docs/evidence')


def load(path):
    return json.loads(path.read_bytes())


def pin(path):
    assert not path.is_symlink(), str(path)
    body = path.read_bytes()
    return dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(),
                mode=stat.S_IMODE(path.stat().st_mode))


def verify_tree(directory, expected):
    observed = {}
    for path in directory.rglob('*'):
        assert not path.is_symlink(), str(path)
        if path.is_file():
            observed[path.relative_to(directory).as_posix()] = pin(path)
    assert observed == expected, str(directory)
    return len(observed)


plan = load(SOURCE / 'sensor-python-source-runtime-import-successor-20261218/import-before.json')
launch = load(OBSERVER / 'launch-before.json')
assert launch['argv'] == plan['argv'] and launch['environment'] == plan['environment']
assert pin(OBSERVER / 'source-used.py')['sha256'] == plan['sourceSha256']
assert load(OBSERVER / 'exit.json')['exit'] == 0
assert load(OBSERVER / 'post-custody-exit.json')['exit'] == 0
counts = {}
for label, directory in [('dependencies', 'dependencies'), ('data', 'owned-tzif')]:
    expected = load(PHASE / (label + '-before.json'))
    assert expected == load(PHASE / (label + '-after.json'))
    counts[label] = verify_tree(TARGET / directory, expected)
for name in ['site-default', 'site-sdist-default', 'site-wheel-positive',
             'site-sdist-positive', 'site-gate-positive']:
    counts[name] = verify_tree(TARGET / name, load(CONSTRUCTION / (name + '-files.json')))
for path, expected in load(CONSTRUCTION / 'physical-receipt.json')['planInputsAfter'].items():
    assert pin(Path(path)) == expected, path
actual = load(PHASE / 'actual-first.json')
assert actual['versions'] == dict(numpy='2.5.5', pandas='3.1.2', dateutil='4.0.0')
assert all(Path(p).is_relative_to(TARGET / 'dependencies')
           for p in actual['moduleOrigins'].values())
assert actual['zoneinfoTZPATH'] == actual['dateutilTZPATH'] == [str(TARGET / 'owned-tzif')]
assert actual['cleanEnvironment'] == plan['environment']
assert actual['startupEnvironmentMetadata']['unexpectedValuesMetadataOnly'] == {
    '__CF_USER_TEXT_ENCODING': {'bytes': 13, 'sha256':
        'bfea86ae0b123713ac5b1af20b2dd4ead4f0bb81822ed654e80347e6fa420f3b'}}
events = load(PHASE / 'audit-first.json')
imports = [e['module'] for e in events if e['event'] == 'import']
assert not any(name.startswith(('open_building_analytics', 'open_fdd')) for name in imports)
assert len(actual['warnings']) == 2
assert all(w['class'] == 'pandas.errors.Pandas4Warning' for w in actual['warnings'])
receipt = dict(status='PASS', scope='SAVED_IMPORT_METADATA_AND_PHYSICAL_BYTES_ONLY',
               files=counts, auditEvents=len(events), importEvents=len(imports),
               metadata=pin(PHASE / 'actual-first.json'), observer=pin(OBSERVER / 'source-used.py'),
               reviewer=pin(Path(__file__)), scientificCalls=0, currentRoot97Verification=False)
Path(__file__).with_name('receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt))
