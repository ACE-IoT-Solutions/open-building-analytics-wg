"""Inspect saved complete results and custody only; no evaluator/oracle imports."""
from pathlib import Path
import hashlib
import json
import gzip
import struct
import pickletools

P = Path('/tmp/oba-zone-three-full-pipeline-source-20261218/qualification-freeze1').resolve()
O = Path('/tmp/oba-zone-three-full-pipeline-native-first-20261218')

def load(p):
    return json.loads(p.read_bytes())

def equal(a, b):
    assert type(a) is type(b), (type(a).__name__, type(b).__name__)
    if type(b) is float:
        assert struct.pack('>d', a) == struct.pack('>d', b)
    elif type(b) is dict:
        assert a.keys() == b.keys()
        for k in b:
            equal(a[k], b[k])
    elif type(b) is list:
        assert len(a) == len(b)
        for x, y in zip(a, b):
            equal(x, y)
    else:
        assert a == b

def canonical(v):
    if type(v) is list:
        return [canonical(x) for x in v]
    if type(v) is dict:
        if set(v) == {'type', 'entries'} and v['type'] == 'dict':
            pairs = [(json.dumps(k, sort_keys=True, separators=(',', ':')), canonical(x))
                     for k, x in v['entries']]
            assert len(pairs) == len(dict(pairs))
            return {'mapping': dict(pairs)}
        return {k: canonical(x) for k, x in v.items()}
    return v

assert load(O/'exit.json') == {'exit': 0}
assert load(O/'complete.json')['totalEntries'] == 61
assert load(O/'all-inputs-attested.json')['nativeEngineEntriesSoFar'] == 0
assert load(O/'post-custody.json') == dict(packet=True, runtime=True, authorities=True,
                                       runtimeMembership=True)
assert load(O/'worker-postflight.json') == dict(runtime=True, origins=True)
plan = load(P/'CASES.json')
hands = load(P/'inputs/WHOLE-HAND8.json')['cases']
extra = load(P/'inputs/WHOLE-HAND17-ADDITIVE.json')
hands += extra['cases']
sides = {r['id']: {k: v for k, v in r.items() if k != 'id'} for r in extra['sidecars25']}
rows = []
warnings = opaque = 0
for n, (route, c) in enumerate([('original', c) for c in plan['originals']] +
                              [('hand', c) for c in hands]):
    d = O/'cases'/str(n).zfill(3)
    assert load(d/'case.json') == c
    assert load(d/'comparison.json') == {'pass': True, 'route': route}
    for label in ('entry-input', 'native-result', 'native-tuple'):
        raw = (d/(label+'.pkl')).read_bytes()
        ops = list(pickletools.genops(raw))
        assert ops[0][0].name == 'PROTO' and ops[0][1] == 5 and ops[-1][0].name == 'STOP'
        opaque += 1
        events = load(d/(label+'.pkl.events.json'))
        assert events['failure'] is None
        warnings += len(events['warnings'])
    actual = json.loads(gzip.decompress((d/'native-tuple.typed.json.gz').read_bytes()))
    assert actual['type'] == 'tuple' and len(actual['values']) == 3
    if route == 'original':
        expected = json.loads(gzip.decompress(Path(c['expected']['path']).read_bytes()))
        assert expected['kind'] == 'pandas-return' and expected['identity'] == c['identity']
        native = actual['values'][2]
        assert native['type'] == 'dict' and len(native['entries']) == 19
        fields = dict(native['entries'])
        assert len(fields) == 19
        translated = {'type': 'tuple', 'values': [actual['values'][0], actual['values'][1],
                                                {'type': 'RuleResult', 'fields': fields}]}
        equal(canonical(translated), canonical(expected['value']))
    else:
        equal(load(d/'logical19.actual.json'), c['expected19'])
        equal(load(d/'sidecars.actual.json'), sides[c['id']])
    rows.append(dict(id=c['id'], route=route, fullSavedOutputChecked=True))

before = load(O/'runtime-actual-before.json')
after = load(O/'runtime-actual-after.json')
for k in ('numpyErrors', 'pandasStringStorage', 'pandasOptions', 'integerLimit',
          'zoneinfoTZPATH', 'dateutilTZPATH', 'warningsFilters'):
    equal(before[k], after[k])
assert not after['loadedForbidden'] and not after['forbiddenImportEvents']
rt = load(P/'RUNTIME.json')
auth = load(P/'AUTHORITIES.json')['files']
manifest = load(P/'MANIFEST.json')['members']
groups = dict(runtime=rt['files'], authorities=auth,
              packet=[{'path': str(P/n), **v} for n, v in manifest.items()])
for group, want in groups.items():
    for phase in ('before', 'after'):
        actual = load(O/(group+'-'+phase+'.json'))
        assert len(actual) == len(want)
        for a, b in zip(actual, want):
            assert a['path'] == b['path']
            for k in ('bytes', 'sha256', 'mode', 'symlinkTarget'):
                if k in b:
                    assert a[k] == b[k]
    for row in want:
        p = Path(row['path'])
        raw = p.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == row['sha256'] and len(raw) == row['bytes']
        assert p.stat().st_mode & 0o777 == row['mode']
        if 'symlinkTarget' in row:
            assert (str(p.readlink()) if p.is_symlink() else None) == row['symlinkTarget']
for inv in rt['inventories'].values():
    p = Path(inv['root'])
    assert sorted(str(a.relative_to(p)) for a in p.rglob('*') if a.is_file()) == sorted(inv['members'])
assert not (O/'first-failure.json').exists()
receipt = dict(
    result='PASS', scope='Saved whole61 output and physical custody review; no evaluator replay',
    originalParity=36, independentHands=25, logicalFieldsPerResult=19,
    opaqueProtocol5CaseRecords=opaque, observedCaseWarnings=warnings,
    runtimePins=len(rt['files']), packetMembers=len(manifest), authorities=len(auth),
    actualVersions=before['versions'], beforeAfterRuntimePoliciesUnchanged=True,
    allCurrentPinsAndClosedRuntimeSetsExact=True, sourceOrScientificCalls=0,
    firstParentCheckerFailure='Expected lexical /tmp packet paths; actual launcher canonicalized '
                              'packet with resolve. Corrected checker uses that exact recorded '
                              'canonical packet path. All original saved outputs unchanged.',
    details=rows,
)
Path(__file__).with_name('receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps({k: v for k, v in receipt.items() if k != 'details'}))
