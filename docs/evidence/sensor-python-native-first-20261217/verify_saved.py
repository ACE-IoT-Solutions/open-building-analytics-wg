"""Author saved-only custody verifier; no native or original implementation import."""
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from campaign import compare

FIRST=Path('/tmp/oba-sensor-python-native-first-20261217')
FINAL=Path('/tmp/oba-sensor-python-native-stale-corrected1-20261217')
EXPECTED=Path('/tmp/oba-sensor-pandas-unified-native-expected-proposal-20261217')
OUT=Path(sys.argv[1]);OUT.mkdir(exist_ok=False)


def pin(path):
    raw=path.read_bytes()
    return dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def source_verify(root):
    for directory,manifest in [('source','source-MANIFEST.json'),('dependencies','dependency-MANIFEST.json')]:
        rows=json.loads((root/manifest).read_bytes());base=root/directory
        assert {p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file() and '__pycache__' not in p.parts}==set(rows)
        for name,row in rows.items():
            path=base/name
            assert not path.is_symlink() and path.stat().st_mode&0o777==row['mode']
            assert pin(path)['bytes']==row['bytes'] and pin(path)['sha256']==row['sha256']


manifest=json.loads((EXPECTED/'MANIFEST.json').read_bytes())
assert hashlib.sha256((EXPECTED/'MANIFEST.json').read_bytes()).hexdigest()=='77cbc5962d24009723bdc48e7418ca8dde7bf6fab188a69b361fd1be39fdce54'
first=manifest['cases'][0]
selected={first['id']:FIRST/'actual-first'/first['id']}
old_rows=[json.loads(line) for line in (FIRST/'continuation123-first/actual-first.jsonl').read_text().splitlines()]
assert len(old_rows)==21
for row in old_rows[:20]:selected[row['caseId']]=FIRST/'continuation123-first'/row['caseId']
new_rows=[json.loads(line) for line in (FINAL/'actual-first/actual-first.jsonl').read_text().splitlines()]
assert len(new_rows)==103
for row in new_rows:
    assert row['caseId'] not in selected
    selected[row['caseId']]=FINAL/'actual-first'/row['caseId']
assert set(selected)=={row['id'] for row in manifest['cases']}
accepted=[];counts={};numeric=0;negative_zero=0

def number_count(value):
    global numeric,negative_zero
    import struct
    if type(value) in (int,float):
        numeric+=1
        if type(value) is float and value==0 and struct.pack('>d',value).hex()=='8000000000000000':negative_zero+=1
    elif isinstance(value,dict):
        for v in value.values():number_count(v)
    elif isinstance(value,list):
        for v in value:number_count(v)

for entry in manifest['cases']:
    case=selected[entry['id']]
    raw=(case/'request.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==entry['request']['sha256']
    expected_raw=Path(entry['expected']['path']).read_bytes();assert hashlib.sha256(expected_raw).hexdigest()==entry['expected']['sha256']
    actual=json.loads((case/'actual.json').read_bytes());expected=json.loads(expected_raw)
    assert not compare(actual,expected,hand_hours=entry['id'].startswith('original44/')),entry['id']
    if 'sourceRefusal' in actual:counts['sourceRefusal']=counts.get('sourceRefusal',0)+1
    else:
        counts['completeEnvelope']=counts.get('completeEnvelope',0)+1
        for frame in actual['results']:
            assert len(frame['result'])==16 and set(frame)=={'result','index','raw','confirmed','plotSeries','debug','seriesIndices'}
            status=frame['result']['status'];counts[status]=counts.get(status,0)+1
    number_count(actual)
    accepted.append(dict(caseId=entry['id'],request=pin(case/'request.json'),expected=pin(Path(entry['expected']['path'])),
        actual=pin(case/'actual.json'),rawNativeReturn=pin(case/'native-return.pickle'),
        sourceEpoch='a993 siblings, AST-equivalent to corrected source' if case.is_relative_to(FIRST) else '0698094a corrected STALE default'))
source_verify(FIRST);source_verify(FINAL)
old_source=json.loads((FIRST/'source-MANIFEST.json').read_bytes());new_source=json.loads((FINAL/'source-MANIFEST.json').read_bytes())
changes=[name for name in old_source if old_source[name]!=new_source[name]]
assert changes==['packages/python/src/open_building_analytics/sensor_sweeps/parameters.py']
assert (FIRST/'dependency-MANIFEST.json').read_bytes()==(FINAL/'dependency-MANIFEST.json').read_bytes()
assert json.loads((FIRST/'first-exit.json').read_bytes())['exit']==1
assert json.loads((FIRST/'continuation123-exit.json').read_bytes())['exit']==1
assert json.loads((FINAL/'first-exit.json').read_bytes())['exit']==0
(OUT/'qualified-members.json').write_text(json.dumps(accepted,indent=2)+'\n')
receipt=dict(scope='Author saved-only closure; independent peer remains required',uniqueAccepted=124,physicalNativeCalls=125,
    inheritedSourceEquivalentSiblingCases=21,correctedEpochAccepted=103,counts=counts,
    numericFields=numeric,negativeZeroFields=negative_zero,
    original44Policy='bool distinct; JSON-number binary64/signedzero exact except three original rational-hours keys1e-12',
    new80Policy='Exact scalar host kinds/keys/binary64; three sourceRefusal outcomes as Root approved',
    sourceChanges=changes,other14256SourceFilesExact=True,dependency4174ZeroDrift=True,
    sourceManifestFilesEach=14257,sourceRuntime='pandas2.3.3/numpy2.3.4/CPython3.13.14',
    sourceOracleRuntime='pandas3.1.2/numpy2.5.5 (unchanged)',defaultNIM4=True,positivePublicOrInstalledClaim=False,
    firstEvents=['Observer int-v-float strengthening corrected only for original44; firstsaved actual retained, not replayed',
                 'Genuine STALE fingerprint default omission; exact source postprocessing applied, only affected path requalified'],
    nativeCallsDuringVerifier=0)
(OUT/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
