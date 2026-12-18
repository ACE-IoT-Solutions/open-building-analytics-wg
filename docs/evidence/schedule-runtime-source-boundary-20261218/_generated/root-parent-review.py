"""Independent saved-data review; no candidate, driver, database or source evaluator imports."""

import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile

base = Path('/tmp/oba-schedule-sql-source-plan-20261218')
handoff = json.loads((base / 'SOURCE-BOUNDARY-HANDOFF.json').read_bytes())
source = Path(handoff['path'])
for row in handoff['files']:
    raw = (source / row['path']).read_bytes()
    assert len(raw) == row['bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256']
portable = handoff['archiveReceipt']
archive = Path(portable['archive'])
assert hashlib.sha256(archive.read_bytes()).hexdigest() == portable['archiveSha256']
with tarfile.open(archive) as tar:
    members = tar.getmembers()
    assert len({member.name for member in members}) == len(members)
    assert all(member.isfile() and not PurePosixPath(member.name).is_absolute()
               and '..' not in PurePosixPath(member.name).parts for member in members)
    raw = tar.extractfile('MANIFEST.json').read()
    assert hashlib.sha256(raw).hexdigest() == portable['manifestSha256']
    rows = json.loads(raw)['members']
    assert len(rows) == portable['payloadMembers'] == 291
    assert len(members) == len(rows) + 1
    assert sum(row['bytes'] for row in rows) == portable['payloadBytes']
    for row in rows:
        raw = tar.extractfile(row['path']).read()
        assert len(raw) == row['bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256']
g = source / '_generated'
observation = g / 'observations'
manifest = json.loads((observation / 'used-source-runtime-manifest.json').read_bytes())
after = json.loads((observation / 'inputs-after.json').read_bytes())
assert len(manifest['inputs']) == len(after) == 152
assert {r['path']: r['sha256'] for r in manifest['inputs']} == {
    r['path']: r['sha256'] for r in after}
server = json.loads((observation / 'server-before.json').read_bytes())['values']
assert server[1:5] == ['UTF8', 'C', 'C', 'UTC'] and server[-1] == '170012'
assert json.loads((observation / 'driver-before.json').read_bytes())['detectorImports'] == []
for name in ['first-commands.json', 'corrected1-commands.json']:
    commands = json.loads((g / name).read_bytes())
    assert next(r for r in commands if r['label'] == 'owned-server-stop')['exit'] == 0
first = json.loads((g / 'first-FIRST-SETUP-RECEIPT.json').read_bytes())
assert first['insertionRecipesObserved'] == first['scalarSELECTs'] == 0
assert 'UndefinedObject' in first['exception'] and first['drift'] == 0
recipes = json.loads((g / 'frozen13/recipes.json').read_bytes())['members']
complete = json.loads((observation / 'complete-first.json').read_bytes())
by_id = {r['id']: r for r in complete['recipes']}
assert len(recipes) == len(by_id) == complete['count'] == 13
assert complete['originalDetectorSELECTs'] == complete['candidateCalls'] == complete['sourceFddReplays'] == 0
failures = successes = stored_rows = 0
for recipe in recipes:
    raw = (g / 'frozen13' / recipe['file']).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == recipe['sha256']
    case = observation / recipe['id']
    assert (case / 'request.json').read_bytes() == raw
    request = json.loads(raw)
    decoded = json.loads((case / 'decoded-strings-before.json').read_bytes())
    for key, value in request['equipment'].items():
        assert decoded['equipment'][key] == {'value': value, 'points': list(map(ord, value))}
    for value, captured in zip(request['columns']['occupancy_status'], decoded['occupancy'], strict=True):
        assert captured == {'value': value, 'points': list(map(ord, value))}
    actual = json.loads((case / 'first-observation.json').read_bytes())
    assert actual == {key: value for key, value in by_id[recipe['id']].items() if key != 'id'}
    assert actual['originalDetectorSELECTs'] == 0 and actual['scientificResult'] is None
    assert actual['retried'] is False
    if 'failure' in actual:
        failures += 1
        assert actual['scalarSELECTs'] == 0 and actual['failure']['sqlstate'] is None
        assert actual['failure']['class'] == ('DataError' if recipe['id'].endswith('-nul') else 'UnicodeEncodeError')
    else:
        successes += 1
        assert actual['scalarSELECTs'] == 1
        assert len(actual['rows']) == len(request['timestampsUtc']) == 4
        for row, occupancy in zip(actual['rows'], request['columns']['occupancy_status'], strict=True):
            assert row[:2] == [request['equipment']['id'], occupancy]
            assert row[2:4] == [row[0].encode('utf8').hex(), occupancy.encode('utf8').hex()]
            # These seven controls contain already-lowercase nonnumeric text, not a general Unicode grammar proof.
            assert row[4] == occupancy and row[5] is None
            stored_rows += 1
assert (failures, successes, stored_rows) == (6, 7, 28)
receipt = {'status': 'PASS: bounded independent saved-data review',
           'handoffFiles': len(handoff['files']), 'archivePayloads': 291,
           'archiveSha256': portable['archiveSha256'], 'sourceRuntimePinsBeforeAfter': 152,
           'firstMetadataFailurePreserved': True, 'actualTextFailures': failures,
           'actualInsertionScalarSuccesses': successes, 'storedRows': stored_rows,
           'detectorCalls': 0, 'candidateCalls': 0,
           'scope': 'One platform Source TEXT materialization/scalar behavior only; no FDD, installed native, broad Unicode, OS/hermetic or cross-platform claim.'}
(Path(__file__).parent / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt))
