"""Saved-only13 original-source observations; no driver/source/candidate imports or calls."""

import collections
import hashlib
import json
from pathlib import Path

P = Path('/tmp/oba-schedule-sql-source-plan-20261218')
A = P / 'source-boundary-actor-corrected1'
B = Path('/tmp/oba-schedule-source-boundary-corrected1-20261218')
O = B / 'observations'
recipes = json.loads((P/'uncased-string-recipes/recipes.json').read_bytes())
manifest = json.loads((A/'SOURCE-RUNTIME-PINS.json').read_bytes())
complete = json.loads((O/'complete-first.json').read_bytes())
assert complete['count'] == 13 and complete['candidateCalls'] == complete['sourceFddReplays'] == complete['originalDetectorSELECTs'] == 0
index = {row['id']: row for row in recipes['members']}
assert len(index) == 13 and {row['id'] for row in complete['recipes']} == set(index)
phases = collections.Counter()
classes = collections.Counter()
stored = 0
for row in complete['recipes']:
    case = O/row['id']
    observation = json.loads((case/'first-observation.json').read_bytes())
    assert observation == {k:v for k,v in row.items() if k != 'id'}
    raw = (case/'request.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == index[row['id']]['sha256']
    request = json.loads(raw)
    decoded = json.loads((case/'decoded-strings-before.json').read_bytes())
    for key, value in request['equipment'].items():
        assert decoded['equipment'][key]['value'] == value
        assert decoded['equipment'][key]['points'] == [ord(c) for c in value]
    for actual, value in zip(decoded['occupancy'], request['columns']['occupancy_status'], strict=True):
        assert actual['value'] == value and actual['points'] == [ord(c) for c in value]
    assert row['originalDetectorSELECTs'] == 0 and row['scientificResult'] is None and row['retried'] is False
    phases[row['phase']] += 1
    if row['phase'] == 'originalTextAdaptationOrInsertion':
        assert row['scalarSELECTs'] == 0 and not (case/'scalar-command-before.json').exists()
        classes[row['failure']['class']] += 1
        assert row['failure']['sqlstate'] is None
    else:
        assert row['phase'] == 'originalTextInsertionAndScalar' and row['scalarSELECTs'] == 1
        assert len(row['rows']) == len(request['timestampsUtc'])
        for i, values in enumerate(row['rows']):
            eq, occupancy, eq_hex, occ_hex, lowered, numeric = values
            assert eq == request['equipment']['id'] and occupancy == request['columns']['occupancy_status'][i]
            assert eq_hex == eq.encode('utf-8').hex() and occ_hex == occupancy.encode('utf-8').hex()
            assert lowered == occupancy.lower() and numeric is None
            stored += 1
assert dict(phases) == {'originalTextAdaptationOrInsertion':6,'originalTextInsertionAndScalar':7}
assert dict(classes) == {'DataError':2,'UnicodeEncodeError':4}
server = json.loads((O/'server-before.json').read_bytes())['values']
assert server[-1] == '170012' and server[1:5] == ['UTF8','C','C','UTC']
commands = json.loads((B/'commands.json').read_bytes())
assert all(row['exit'] == 0 for row in commands) and commands[-1]['label'] == 'owned-server-stop'
assert not (B/'db/postmaster.pid').exists()
for filename in (B/'inputs-after-launch.json',O/'inputs-after.json'):
    after = json.loads(filename.read_bytes())
    assert len(after) == len(manifest['inputs']) == 152
    assert all(a['path'] == b['path'] and a['sha256'] == b['sha256'] for a,b in zip(after,manifest['inputs'],strict=True))
for row in manifest['inputs']:
    assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest() == row['sha256']
r = {'scope':'Saved-only original Source13 insertion/scalar evidence, no FDD/native qualification',
     'observations':13,'phases':dict(phases),'observedExceptionClasses':dict(classes),
     'successfulStoredRows':stored,'sourceDetectorSELECTs':0,'candidateCalls':0,
     'runtime':'Actual Homebrew PostgreSQL17.12/UTF8/C/C/UTC; external server dylibs not fully pinned',
     'inputPinsBeforeAfter':152,'drift':0,'ownedStopExit':0,
     'firstMetadataFailurePreserved':'/tmp/oba-schedule-source-boundary-first-20261218',
     'noScientificResultOrGeneralUnicodeParityClaim':True}
(B/'SAVED-REVIEW-RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
