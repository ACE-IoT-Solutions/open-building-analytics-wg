"""Independent pin, fixture-adapter, exact-rich-output and ABI verification; no evaluator."""
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import subprocess

import jsonschema
from referencing import Registry, Resource

OUT = Path('/tmp/oba-vpacc-first-replay-independent-peer-20261215')
RUN = Path('/tmp/oba-vpacc-first-native-replay-20261215')
PACK = Path('/tmp/oba-vpacc-native-blind-contract-20261215')
AUTH = Path('/tmp/oba-vpacc-native-contract-corrections-20261215')
PINS = []


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pinned(path, expected):
    actual = sha(path)
    PINS.append({'path': str(path), 'expected': expected, 'actual': actual, 'pass': actual == expected})
    assert actual == expected, str(path)


def object_unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError('Duplicate JSON key: ' + key)
        result[key] = value
    return result


def bad_constant(value):
    raise ValueError('Non-JSON constant: ' + value)


def parse(text):
    return json.loads(text, object_pairs_hook=object_unique, parse_constant=bad_constant)


def read(path):
    return parse(path.read_text())


def lines(path):
    return [parse(line) for line in path.read_text().splitlines()]


def difference(actual, expected, path=''):
    if type(expected) is dict:
        if type(actual) is not dict or actual.keys() != expected.keys():
            return [path + ': exact keyset/object differs']
        return [error for key, value in expected.items()
                for error in difference(actual[key], value, path + '/' + key)]
    if type(expected) is list:
        if type(actual) is not list or len(actual) != len(expected):
            return [path + ': array shape/type differs']
        return [error for i, value in enumerate(expected)
                for error in difference(actual[i], value, path + '/' + str(i))]
    if expected is None or type(expected) in (str, bool):
        return [] if type(actual) is type(expected) and actual == expected else [path + ': scalar kind/value differs']
    if type(expected) in (int, float) and type(actual) in (int, float):
        try:
            a, b = float(actual), float(expected)
            if math.isfinite(a) and math.isfinite(b) and struct.pack('!d', a) == struct.pack('!d', b):
                return []
        except (OverflowError, ValueError):
            pass
    return [path + ': exact finite binary64 differs']


pinned(RUN / 'input-freeze.json', '5da63c0724473c6824263579905a3864eb26ad3a46da72c6ea89b66986056098')
freeze = read(RUN / 'input-freeze.json')
pinned(PACK / 'manifest.json', '783a94a40585c59304947e36b76fb2ecdf51d37ae4b84a2c69c118263378962e')
for rel, digest in read(PACK / 'manifest.json')['files'].items():
    pinned(PACK / rel, digest)
for entry in freeze['authorityInputs']:
    pinned(Path(entry['path']), entry['sha256'])
for name, digest in [('requests.jsonl', freeze['requestSha256']), ('expectations.jsonl', freeze['expectationsSha256'])]:
    pinned(RUN / name, digest)
for candidate in freeze['candidateFreezes']:
    folder = Path('/tmp/oba-vpacc-' + candidate['language'] + '-blind-20261215')
    pinned(folder / 'FREEZE.json', candidate['manifestSha256'])
    data = read(folder / 'FREEZE.json')
    for rel, digest in data['files'].items():
        pinned(folder / rel, digest)
    assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=folder, text=True).strip() == candidate['commit']
    assert not subprocess.check_output(['git', 'status', '--porcelain'], cwd=folder, text=True)
    if candidate['language'] == 'rust':
        pinned(folder / 'target/debug/oba-vpacc-private-candidate', data['binarySha256'])
for name in ['identity', 'admission', 'text']:
    folder = Path('/tmp/oba-vpacc-native-blind-contract-' + name + '-overlay-20261215')
    manifest = read(folder / 'manifest.json')
    assert manifest['sourcePacketSha256'] == sha(PACK / 'manifest.json')
    # Both frozen candidates carry the overlay manifest as an independently pinned file.
    rust_rel = 'authority/' + name + '/manifest.json'
    pinned(folder / 'manifest.json', read(Path('/tmp/oba-vpacc-rust-blind-20261215/FREEZE.json'))['files'][rust_rel])
    for rel, digest in manifest['files'].items():
        pinned(folder / rel, digest)
locators = read(PACK / 'sources/locators.json')
for value in locators.values():
    if isinstance(value, dict) and value.get('sourceId') in ['nistir-6964', 'nistir-6994']:
        pinned(Path('/tmp/oba-vpacc-source-review-20261215') / (value['sourceId'].replace('-', '') + '.pdf'), value['sha256'])

# Rebuild only the declared transport using csv.reader, independently of Root's DictReader adapter.
number = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?', re.ASCII)


def literal(cell):
    if cell == '':
        return None
    if cell.lower() in ('true', 'false'):
        return cell.lower() == 'true'
    if number.fullmatch(cell):
        value = float(cell)
        return value if math.isfinite(value) else None
    return cell


requests = lines(RUN / 'requests.jsonl')
expected = lines(RUN / 'expectations.jsonl')
index = read(RUN / 'case-index.json')
reconstructed = []
ledger = read(AUTH / 'docs/evidence/vpacc-rich-hand-contracts/_generated/case-ledger.json')
for item in ledger:
    case_path = AUTH / item['sourceCase']
    case = read(case_path)
    if 'typedInput' in case:
        frame = read(case_path.parent / case['typedInput']['path'])
    else:
        with (AUTH / item['sourceInput']).open(newline='') as stream:
            grid = list(csv.reader(stream))
        headers, rows = grid[0], grid[1:]
        assert len(set(headers)) == len(headers) and all(len(row) == len(headers) for row in rows)
        columns = {key: [row[i] for row in rows] for i, key in enumerate(headers)}
        frame = {'timestamps': columns.pop('timestamp_utc'), 'equipment_ids': columns.pop('equipment_id'),
                 'columns': {key: list(map(literal, values)) for key, values in columns.items()}}
    request = {'ruleId': case['vpaccBinding']['channel'], 'params': case['params'],
               'vpaccBinding': case['vpaccBinding'], 'frame': frame}
    identity = 'original73/' + item['case']
    reconstructed.append((identity, request, read(AUTH / item['richExpected'])))
supplement = AUTH / 'docs/evidence/vpacc-rich-supplement/_generated'
for path in sorted((supplement / 'input').glob('*.json')):
    reconstructed.append(('supplement12/' + path.stem, read(path), read(supplement / 'expected' / path.name)))
assert len(reconstructed) == len(requests) == len(expected) == len(index) == freeze['cases'] == 85
for i, (identity, request, wanted) in enumerate(reconstructed):
    assert index[i] == {'line': i + 1, 'identity': identity}
    assert expected[i]['identity'] == identity
    assert not difference(requests[i], request), identity
    assert not difference(expected[i]['expected'], wanted), identity

resources = []
for path in (PACK / 'schemas').glob('*.json'):
    schema = read(path)
    jsonschema.Draft202012Validator.check_schema(schema)
    resources.append((path.name, Resource.from_contents(schema)))
registry = Registry().with_resources(resources)
validator = jsonschema.Draft202012Validator(read(PACK / 'schemas/vpacc-native-result.schema.json'), registry=registry)

# Controls demonstrate the verifier rejects permissive comparison pitfalls.
controls = [({'raw': [0]}, {'raw': [False]}), ({'n': 0.0}, {'n': -0.0}),
            ({'n': '1'}, {'n': 1}), ({'n': 1.0000000000000002}, {'n': 1.0}),
            ({'a': 1, 'extra': 2}, {'a': 1}), ({'a': []}, {'a': [None]})]
assert all(difference(a, b) for a, b in controls)
results = {}
for language in ['python', 'rust']:
    output = lines(RUN / (language + '-first.jsonl'))
    assert len(output) == 85
    records = []
    for i, (actual, expectation) in enumerate(zip(output, expected)):
        wanted = expectation['expected']
        errors = difference(actual, wanted)
        for label, value in [('actual', actual), ('expected', wanted)]:
            errors.extend(label + ' schema: ' + str(error.json_path) + ': ' + error.message
                          for error in validator.iter_errors(value))
        if 'raw' in actual:
            arrays = [actual['raw'], actual['confirmed']]
            arrays.extend(v for v in actual['diagnostics'].values() if type(v) is list)
            if any(len(array) != len(actual['raw']) for array in arrays):
                errors.append('all per-row diagnostics must align')
        records.append({'line': i + 1, 'identity': expectation['identity'], 'pass': not errors, 'errors': errors})
    results[language] = {'passed': sum(r['pass'] for r in records), 'failed': sum(not r['pass'] for r in records),
                         'captureSha256': sha(RUN / (language + '-first.jsonl')), 'records': records}
receipt = {'scope': 'Independent first-replay serialization/schema/transport verification only; no evaluator execution or capability admission',
           'pinsVerified': len(PINS), 'adapterCasesReconstructed': 85, 'strictComparatorNegativeControls': len(controls),
           'results': results, 'pins': PINS}
(OUT / '_generated/first-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps({k: {x: y for x, y in v.items() if x != 'records'} for k, v in results.items()}, indent=2))
assert all(value['failed'] == 0 for value in results.values())
