"""Saved-only proposed final ABI fixtures. No evaluator imports or calls."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

OLD = Path('/tmp/oba-openfdd-sensor-reference-first-20261217')
FIRST = Path('/tmp/oba-sensor-pandas-additional-reference-corrected1-20261217/actual-first')
SECOND = Path('/tmp/oba-sensor-pandas-additional-reference-remaining39-first-20261217/actual-first')
THIRD = Path('/tmp/oba-sensor-pandas-additional-reference-remaining18-first-20261217/actual-first')
REQUESTS = Path('/tmp/oba-sensor-pandas-additional-domains-corrected1-20261217')
INDICES = Path('/tmp/oba-sensor-original43-saved-index-review-20261217')
OUT = Path(sys.argv[1]); OUT.mkdir(exist_ok=False)
rows = []


def pin(path):
    raw = path.read_bytes()
    return dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def save(name, request, expected, provenance):
    case = OUT / name;case.mkdir(parents=True)
    (case/'request.json').write_bytes(request)
    (case/'proposed-native-expected.json').write_text(json.dumps(expected,ensure_ascii=True,indent=2,allow_nan=False)+'\n')
    rows.append(dict(id=name,request=pin(case/'request.json'),expected=pin(case/'proposed-native-expected.json'),
                     provenance=provenance))


hand_manifest = json.loads((OLD/'inputs/combined-hand-MANIFEST.json').read_bytes())
for row in hand_manifest['files']:
    if not row['path'].endswith('/pandas-request.json'):
        continue
    relative = Path(row['path']).parent
    case = OLD/'pandas-source-plus-dynamic1-first'/relative
    request = (case/'request.json').read_bytes()
    assert hashlib.sha256(request).hexdigest() == row['sha256']
    expected_file = OLD/'inputs'/relative/'pandas-expected.json'
    expected = json.loads(expected_file.read_bytes())
    source_indices = []
    for frame in expected['results']:
        index_file = INDICES/relative/'actual-indices.json'
        frame['seriesIndices'] = json.loads(index_file.read_bytes())
        source_indices.append(pin(index_file))
    save('original44/'+relative.name,request,expected,
         dict(kind='Original complete hand expected plus separate trusted original index sidecar',
              handExpected=pin(expected_file),originalActual=pin(case/'actual.json'),indices=source_indices))

captured = {}
for epoch in [FIRST,SECOND,THIRD]:
    for line in (epoch/'actual-first.jsonl').read_text().splitlines():
        row = json.loads(line);case=epoch/row['caseId']
        assert row['caseId'] not in captured
        raw=bytes.fromhex(row['actualHex'])
        assert raw==(case/'original-actual.json').read_bytes()
        captured[row['caseId']] = (case,json.loads(raw))
assert len(captured)==78
manifest=json.loads((REQUESTS/'MANIFEST.json').read_bytes())
for entry in manifest['cases']:
    name=entry['id'];raw=(REQUESTS/entry['path']).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==entry['sha256']
    request=json.loads(raw)
    provenance=dict(kind='Actual original source output; not candidate-derived',requestManifestSha256=
                    'cb14c4aaebd1a0a3cb6fe6b6aad8caf9b3f6fc5f815d313cfa2a1f8f0aa235f3')
    if name in captured:
        case, expected = captured[name]
        provenance['originalActual']=pin(case/'original-actual.json')
        if 'sourceRefusal' in expected:
            expected={k:v for k,v in expected.items() if k!='disposition'}
            expected.update(profileId=request['profileId'],policyId='openfdd-sensor-sweeps-16b34032-pandas-product-v1')
            provenance['reviewRequired']=True
        else:
            provenance['indices']=[]
            for i, frame in enumerate(expected['results']):
                index_file=case/('frame-'+str(i)+'-actual-indices.json')
                frame['seriesIndices']=json.loads(index_file.read_bytes())
                provenance['indices'].append(pin(index_file))
    else:
        assert name in ['sv-range-index-duplicate','sv-range-index-positional']
        case=(FIRST if name.endswith('duplicate') else SECOND)/name
        message=('cannot reindex on an axis with duplicate labels' if name.endswith('duplicate')
                 else 'Given date string "a" not likely a datetime')
        expected=dict(profileId=request['profileId'],policyId='openfdd-sensor-sweeps-16b34032-pandas-product-v1',
                      sourceRefusal=dict(sourceType='builtins.ValueError',phase='original-result-projection',message=message))
        provenance.update(originalBodyAbsent=True,reviewRequired=True,
            originalPickle=pin(case/'frame-0.pickle'),originalIndices=pin(case/'frame-0-actual-indices.json'),
            originalErrorTrace=pin(case.parent/'first-error.txt'))
    save('additional80/'+name,raw,expected,provenance)
assert len(rows)==124
(OUT/'MANIFEST.json').write_text(json.dumps(dict(scope='Proposed unified native ABI before candidate calls; three source refusals require Root review',
    original44Preserved=True,newSourceRequests=80,cases=rows),indent=2)+'\n')
print(json.dumps(dict(cases=len(rows),manifestSha256=hashlib.sha256((OUT/'MANIFEST.json').read_bytes()).hexdigest())))
