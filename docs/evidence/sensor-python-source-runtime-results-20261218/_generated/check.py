"""Saved JSON/binary verification only; no candidate imports or pickle loads."""

import hashlib
import json
import math
from pathlib import Path
import struct


HERE = Path(__file__).parent
ROOT = Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg')
FIRST = Path('/tmp/oba-sensor-native-source-runtime-campaign-first-20261218')
NEXT = Path('/tmp/oba-sensor-native-source-runtime-campaign-continuation1-20261218')
PACKET = ROOT / 'docs/evidence/sensor-python-source-runtime-campaign-precall-20261218'


def load(path):
    return json.loads(path.read_bytes())


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def pin(path):
    body = path.read_bytes()
    return {'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest()}


def bits(value):
    return struct.pack('>d', float(value))


def compare(actual, expected, hand=False, path=''):
    if hand and (type(actual) is bool or type(expected) is bool):
        assert type(actual) is type(expected) and actual == expected, path
        return
    if hand and isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        assert math.isfinite(actual) and math.isfinite(expected), path
        if path.rsplit('/', 1)[-1] in {'fault_hours', 'covered_hours', 'silence_hours'}:
            if abs(float(actual) - float(expected)) <= 1e-12:
                assert not (actual == expected == 0 and bits(actual) != bits(expected)), path
                return
        assert bits(actual) == bits(expected), path
        return
    assert type(actual) is type(expected), path
    if type(expected) is float:
        assert math.isfinite(actual) and math.isfinite(expected) and bits(actual) == bits(expected), path
    elif type(expected) is dict:
        assert actual.keys() == expected.keys(), path
        for name in expected:
            compare(actual[name], expected[name], hand, path + '/' + name.replace('~', '~0').replace('/', '~1'))
    elif type(expected) is list:
        assert len(actual) == len(expected), path
        for number, (a, e) in enumerate(zip(actual, expected, strict=True)):
            compare(a, e, hand, path + '/' + str(number))
    else:
        assert actual == expected, path


def frozen(entry):
    path = Path(entry['path'])
    assert pin(path) == {key: entry[key] for key in ('bytes', 'sha256')}
    return path


def custody(base, names):
    result = {}
    for name in names:
        summary = load(base / (name + '-observer/physical-after/complete.json'))
        assert not summary['drifts'] and len(summary['trees']) == 7
        assert all(row['zeroDrift'] for row in summary['trees'].values())
        result[name] = summary
    return result


def main():
    plan = load(PACKET / '_generated/launch-before.json')
    for name, expected in plan['pins'].items():
        assert pin(Path(name)) == expected, name
    selection = load(PACKET.parent / 'sensor-python-source-runtime-prototype-20261218/_generated/selection.json')
    inputs = load(Path(selection['references']['public124']['path']))['cases']
    membermap = []
    for carrier, count in [('json-text', 124), ('json-bytes', 124), ('csv-text', 123), ('csv-bytes', 123)]:
        selected = inputs if carrier.startswith('json') else [row for row in inputs if 'input' in row['csv']]
        records = lines(NEXT / carrier / 'actual-first.jsonl')
        assert len(records) == count and [r['caseId'] for r in records] == [r['id'] for r in selected]
        for record, row in zip(records, selected, strict=True):
            expected = load(frozen(row['expected']))
            frozen(row['request'])
            compare(record['actual'], expected, row['id'].startswith('original44/'))
            actual = NEXT / carrier / row['id'] / 'actual.json'
            compare(load(actual), record['actual'])
            assert (actual.parent / 'native-return.pickle').is_file()
            assert (actual.parent / 'request.json').read_bytes() == frozen(row['request']).read_bytes()
            assert load(actual.parent / 'comparison.json') == {'issues': []}
            membermap.append({'carrier': carrier, 'id': row['id'], 'actual': str(actual),
                              'actualPin': pin(actual), 'expectedPin': pin(frozen(row['expected']))})
        assert load(NEXT / carrier / 'complete.json')['passed'] == count
    controls = load(PACKET / '_generated/static-atomic-controls.json')['cases']
    for phase, count in [('static', 128), ('atomic', 4)]:
        selected = [row for row in controls if (row['detectorFramesExpected'] == 0) == (phase == 'static')]
        records = lines(NEXT / phase / 'actual-first.jsonl')
        assert len(records) == count and [r['id'] for r in records] == [r['id'] for r in selected]
        for record, row in zip(records, selected, strict=True):
            checked = record['actual']
            if row['comparisonPolicy'].startswith('Exact error keys/code/path'):
                assert set(checked) == {'profileId', 'policyId', 'error'}
                assert set(checked['error']) == {'code', 'path', 'message'}
                assert type(checked['error']['message']) is str and checked['error']['message']
                checked = {**checked, 'error': {k: v for k, v in checked['error'].items() if k != 'message'}}
            compare(checked, load(frozen(row['expected'])), phase == 'atomic')
            assert not record['touches'] and len(record['detectorFrames']) == row['detectorFramesExpected']
            assert load(NEXT / phase / row['id'] / 'comparison.json') == {'issues': []}
        assert load(NEXT / phase / 'complete.json')['passed'] == count
    gates = load(Path(selection['references']['metadata20']['path']))['cases']
    for fixture, count in [('unregistered-default', 8), ('registered-positive', 12)]:
        selected = [row for row in gates if row['fixture'] == fixture]
        records = lines(FIRST / ('metadata-' + fixture) / 'actual-first.jsonl')
        assert len(records) == count and [r['id'] for r in records] == [r['id'] for r in selected]
        for record, row in zip(records, selected, strict=True):
            assert record['actual'] == {'profileId': None,
                'policyId': 'openfdd-sensor-sweeps-16b34032-pandas-product-v1', 'error': row['expected']}
            assert not record['touches'] and not record['detectorCalls'] and not record['sensorEngineImported']
    groups = load(Path(selection['references']['source80Duration']['path']))['groups']
    duration = lines(FIRST / 'duration/actual-first.jsonl')
    assert len(duration) == 8
    for record, (group, route) in zip(duration, [(group, route) for group in groups for route in ['raw', 'series']], strict=True):
        assert record['unit'] == group['unit'] and record['route'] == route
        raw = (FIRST / 'duration' / (group['unit'] + '-' + route) / 'actual-first.bin').read_bytes()
        values = struct.unpack('=' + 'd' * len(group['ticks']), raw)
        for actual, encoded, expected in zip(values, record['values'], group['expected'], strict=True):
            assert bits(actual).hex() == encoded['bits'] and math.isnan(actual) == encoded['nan']
            if expected['kind'] == 'nan':
                assert math.isnan(actual)
            else:
                assert not math.isnan(actual) and bits(actual).hex() == expected['sourceBits']
    clock = lines(FIRST / 'clock/actual-first.jsonl')
    assert len(clock) == 23 and clock[-1]['id'] == 'grammar-7'
    assert not (FIRST / 'clock/complete.json').exists()
    assert not (FIRST / 'clock/grammar-8/actual-first.json').exists()
    first_custody = custody(FIRST, [phase['id'] for phase in plan['phases'][:4]])
    next_custody = custody(NEXT, [phase['id'] for phase in plan['phases'][4:]])
    assert load(NEXT / 'complete.json')['completedRequests'] == 626
    assert load(Path('/tmp/oba-sensor-native-source-runtime-campaign-outer-first-20261218/exit.json'))['exit'] == 1
    assert load(Path('/tmp/oba-sensor-native-source-runtime-continuation1-outer-first-20261218/exit.json'))['exit'] == 0
    (HERE / 'membermap.json').write_text(json.dumps(membermap, indent=2) + '\n')
    receipt = {'scope': 'SAVED_ONLY_NO_CANDIDATE_IMPORTS_OR_PICKLE_LOADS', 'status': 'PASS',
        'publicCarriers': 494, 'static': 128, 'atomic': 4, 'metadata': 20,
        'durationCalls': 8, 'durationObservations': 160, 'clockStructuredObservations': 23,
        'clockRawLibraryExceptions': 1, 'clockPhaseComplete': False,
        'cumulativeAttemptedRequests': 678, 'continuation626Passed': True,
        'pristine678PassClaim': False, 'currentRoot97Qualification': False,
        'firstCustody': first_custody, 'continuationCustody': next_custody,
        'checker': pin(Path(__file__)), 'membermap': pin(HERE / 'membermap.json')}
    (HERE / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({'status': 'PASS', 'publicCarriers': 494, 'continuation': 626,
                      'cumulativeAttempts': 678, 'clockPhaseComplete': False}))


if __name__ == '__main__':
    main()
