"""Independent saved-only component comparison; no scientific imports or calls."""
import hashlib
import json
from pathlib import Path
import struct

root = Path('/tmp/oba-sensor-numeric-diff-storage-precall-20261218')
out = Path('/tmp/oba-sensor-numeric-diff-storage-parent-review-20261218')
plan = json.loads((root / 'launch-before.json').read_bytes())
for name, digest in plan['sourcePins'].items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
controls = json.loads((root / 'numeric-diff-precall.json').read_bytes())['controls']
rows = [json.loads(line) for line in (root / 'first/actual-first.jsonl').read_bytes().splitlines()]
assert len(rows) == len(controls) == 12
assert len({row['id'] for row in rows}) == 12
checked = 0
for case, row in zip(controls, rows, strict=True):
    assert row['id'] == case['id']
    assert 'exception' not in row
    assert row['inputStorageUnchanged']
    assert row['inputStorage'] == row['inputStorageAfter']
    for phase in ('input', 'diff', 'abs'):
        storage = row[phase + 'Storage']
        assert storage['shape'] == [len(row[phase]['values'])]
        if storage['kind'] == 'O':
            assert storage['bytesHex'] is None
            assert all(cell['class'] in ('builtins.float','builtins.int','builtins.bool') for cell in row[phase+'Cells'])
        else:
            raw = bytes.fromhex(storage['bytesHex'])
            assert len(raw) == storage['shape'][0] * storage['itemsize']
            if storage['kind'] == 'f':
                width = storage['itemsize']
                endian = storage['dtypeString'][0]
                for i, cell in enumerate(row[phase+'Cells']):
                    native = raw[i*width:(i+1)*width]
                    if endian == '<':
                        native = native[::-1]
                    assert native.hex() == cell['floatBits']
    if case.get('policy') == 'observe-only':
        continue
    assert row['policy'] == 'declared'
    assert row['input']['dtype'] == case['dtype']
    for phase in ('diff', 'abs'):
        values = []
        if phase+'Bits' in case:
            for bits in case[phase+'Bits']:
                values.append({'kind':'NaN'} if bits is None else {'kind':'float','bits':bits})
        else:
            for value in case[phase]:
                values.append({'kind':'NaN'} if value is None else {'kind':'bool','value':value} if type(value) is bool else {'kind':'int','value':str(value)})
        assert row[phase] == {'dtype':case['diffDtype'],'values':values}
    checked += 1
post = json.loads((root / 'first/post.json').read_bytes())
assert post['dependenciesZeroDrift'] and post['numpyErrorsUnchanged']
assert post['numpyErrorsBefore'] == post['numpyErrorsAfter']
assert (root/'first/dependencies-before.json').read_bytes() == (root/'first/dependencies-after.json').read_bytes()
assert json.loads((root/'first/complete.json').read_bytes()) == {'calls':12,'declaredPass':10,'unassertedObservations':2}
receipt = {'scope':'Independent saved-only whole component and storage review; no scientific imports or replay','declaredCases':checked,'observationsOnly':2,'allSourcePinsMatch':True,'numericStorageMatchesCapturedCellBits':True,'numpyErrorStateUnchanged':True,'dependencyStateUnchanged':True,'rawSha256':hashlib.sha256((root/'first/actual-first.jsonl').read_bytes()).hexdigest()}
with (out/'saved-review.json').open('x') as stream:
    json.dump(receipt,stream,indent=2)
    stream.write('\n')
print(json.dumps(receipt))
