"""Saved bodies only; no Axon import, evaluator, image or source mutation."""
import hashlib
import json
from pathlib import Path
import subprocess

base = Path('/tmp/oba-apar-axon-yearzero-first-20261217')
out = Path(__file__).parent
sha = lambda body: hashlib.sha256(body).hexdigest()
packet = (base / 'frozen-controls.json').read_bytes()
assert packet == subprocess.check_output([
    'git', 'show', '13c2f15f:docs/evidence/apar-axon-production-admission-plan-20261217/year-zero-controls.json'
], cwd='/Users/acedrew/aceiot-projects/open-building-analytics-wg')
assert (base / 'before.json').read_bytes() == (base / 'after.json').read_bytes()
before = json.loads((base / 'before.json').read_bytes())
assert before['image']['imageId'] == '477cbdb3f5a5f5fb64e59c4b536040c89f2c014272fb5507f838347d685a292a'
library = base / 'source/packages/axon/lib/xeto/aceiot.oba.xetolib'
assert sha(library.read_bytes()) == before['librarySha256']
days = sum(366 if y % 4 == 0 and (y % 100 != 0 or y % 400 == 0) else 365 for y in range(1970))
assert -days * 86400 == -62167219200
assert -days * 86400 + 59 * 86400 == -62162121600
rows = []
for control in json.loads(packet)['controls']:
    case = base / 'cases' / control['id']
    actual_body = (case / 'actual.json').read_bytes()
    actual = json.loads(actual_body)
    stdout = (case / 'stdout.txt').read_text()
    if 'expectedError' in control:
        line = next(line for line in stdout.splitlines() if line.startswith('ERROR: OBA_APAR_ERROR:'))
        assert json.loads(line.removeprefix('ERROR: OBA_APAR_ERROR:')) == actual['error']
        for key, value in control['expectedError'].items():
            assert actual['error'][key] == value
    else:
        captured = stdout.split('OBA_BEGIN\n', 1)[1].split('\nOBA_END', 1)[0]
        assert json.loads(captured) == actual
        expected = {'seconds': control['expectedProjectedSeconds']}
        if 'expectedNanoseconds' in control:
            expected['nanoseconds'] = control['expectedNanoseconds']
            assert [str(int(s) * 10**9) for s in expected['seconds']] == expected['nanoseconds']
        assert expected == actual
    assert (case / 'request.axon').is_file() and (case / 'invocation.json').is_file()
    rows.append({'id': control['id'], 'actualSha256': sha(actual_body), 'savedStdoutExact': True})
assert len(rows) == 8
receipt = {'decision': 'SAVED_EVIDENCE_CLEAR', 'packetSha256': sha(packet), 'controls': rows,
           'scope': 'Eight native clock controls only; no full science/351 or cross-language domain claim.',
           'nativeExecution': False, 'librarySha256': before['librarySha256']}
(out / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
print('Eight saved native controls match frozen hand packet and actual captured stdout; custody exact.')
