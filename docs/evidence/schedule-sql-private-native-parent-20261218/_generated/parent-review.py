"""Independent archive and saved full-body review; no database or evaluator imports."""

import copy
import hashlib
import json
from pathlib import Path, PurePosixPath
import struct
import tarfile

ROOT = Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
NATIVE = Path('/tmp/oba-schedule-sql-native-corrected2-20261218')
ARTIFACT = Path('/tmp/oba-schedule-sql-artifacts-corrected2-20261218')
PORTABLE = Path('/tmp/oba-schedule-sql-private-native-portable-20261218')
OUT = Path(__file__).parent


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()


def equal(a, e):
    if type(e) in (int, float):
        assert type(a) in (int, float)
        assert struct.pack('>d', float(a)) == struct.pack('>d', float(e))
    elif isinstance(e, dict):
        assert type(a) is dict and a.keys() == e.keys()
        for k in e:
            equal(a[k], e[k])
    elif isinstance(e, list):
        assert type(a) is list and len(a) == len(e)
        for x, y in zip(a, e, strict=True):
            equal(x, y)
    else:
        assert type(a) is type(e) and a == e


receipt = load(PORTABLE / 'receipt.json')
archive = Path(receipt['archive'])
assert digest(archive) == receipt['archiveSha256']
with tarfile.open(archive) as tar:
    members = tar.getmembers()
    names = [m.name for m in members]
    assert len(names) == len(set(names))
    assert all(m.isfile() and not PurePosixPath(m.name).is_absolute()
               and '..' not in PurePosixPath(m.name).parts for m in members)
    manifest_bytes = tar.extractfile('MANIFEST.json').read()
    assert hashlib.sha256(manifest_bytes).hexdigest() == receipt['manifestSha256']
    manifest = json.loads(manifest_bytes)['files']
    assert set(names) == {r['name'] for r in manifest} | {'MANIFEST.json'}
    expanded = 0
    for row in manifest:
        raw = tar.extractfile(row['name']).read()
        assert len(raw) == row['bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256']
        expanded += len(raw)
assert len(manifest) == receipt['payloadMembers'] == 15581
assert expanded == receipt['payloadBytes'] == 177118790
fixtures = load(ROOT / 'packages/r/conformance/_generated/source-profile-fixtures.json')
by_id = {(r['ruleId'], r['caseId']): r for r in fixtures['records']}
membership = load(ARTIFACT / 'inputs/ORIGINAL525-MEMBERSHIP.json')
assert len(membership) == 525
transport = load(ARTIFACT / 'inputs/native-transport-controls/recipes.json')
counts = {}
for backend in ['postgres', 'duckdb']:
    success = refusal = 0
    for index, item in enumerate(membership):
        folder = NATIVE / (backend + '-original525') / f'{index:03}'
        invocation = load(folder / 'invocation.json')
        assert (invocation['ruleId'], invocation['caseId']) == (item['ruleId'], item['caseId'])
        reference = by_id[item['ruleId'], item['caseId']]
        assert (folder / 'request.json').read_bytes() == reference['request'].encode()
        assert load(folder / 'exit.json')['returncode'] == 0
        actual = load(folder / 'stdout.json')
        equal(actual, reference['expected'])
        refusal += 'error' in actual
        success += 'error' not in actual
    assert success == 395 and refusal == 130
    for index, row in enumerate(transport['negative'] + transport['positive']):
        folder = NATIVE / (backend + '-transport17') / f'{index:02}-{row["id"]}'
        if 'expected' in row:
            expected = row['expected']
        else:
            ref = row['fullExpectedRef']
            expected = copy.deepcopy(by_id[ref['ruleId'], ref['caseId']]['expected'])
            identity_edit = row.get('handIdentityEdit')
            if identity_edit is not None:
                assert type(identity_edit) is dict
                expected.update(identity_edit)
        equal(load(folder / 'stdout.json'), expected)
        assert load(folder / 'exit.json')['returncode'] == 0
    counts[backend] = dict(originalFullBodies=525, success=success, refusal=refusal,
                           transportBodies=17)
closure = load(NATIVE / 'owned-runtime-closure.json')
assert closure == dict(stopCode=0, postmasterPidExists=False, executableDrift=False)
assert not (NATIVE / 'pg-data/postmaster.pid').exists()
result = dict(status='PASS', engines=counts, archivePayloads=len(manifest),
              archivePayloadBytes=expanded, archiveSha256=receipt['archiveSha256'],
              ownedRuntimeClosure=closure, scientificReplays=0, evaluatorImports=0,
              reviewerSha256=digest(Path(__file__)),
              scope='Independent archive closure and full1050+34 public-body comparison; typed-fetch and scalar checks separately retained')
(OUT / 'receipt.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result))
