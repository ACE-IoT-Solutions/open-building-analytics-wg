"""Read saved outputs and frozen authority only; no SDK or database execution."""
from pathlib import Path
from decimal import Decimal
import hashlib
import json
import pickle
import stat
import struct

PACKET = Path('/tmp/oba-utility-si-public-installed-stage5-source-precall-20261218')
BASE = Path('/tmp/oba-utility-si-public-installed-stage5-native14-first-20261218')
ACTUAL = BASE / 'actual'
PLAN = json.loads((PACKET / 'plan.json').read_bytes())
CONTEXT = Path(PLAN['installedRoots']['context'])
MANIFEST = json.loads((CONTEXT / 'spec/evaluation-profiles/_generated/utility-si-v1.json').read_bytes())

def exact(a, b):
    assert type(a) is type(b), (type(a), type(b))
    if isinstance(a, float):
        assert struct.pack('>d', a) == struct.pack('>d', b)
    elif isinstance(a, dict):
        assert a.keys() == b.keys()
        for k in a:
            exact(a[k], b[k])
    elif isinstance(a, list):
        assert len(a) == len(b)
        for x, y in zip(a, b):
            exact(x, y)
    else:
        assert a == b

def authority(ref):
    p = CONTEXT / ref['path']
    raw = p.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ref['sha256']
    return json.loads(raw)

def wire(v):
    if isinstance(v, Decimal):
        p = v.as_tuple()
        return dict(kind='decimal', text=str(v), tuple=[p.sign, list(p.digits), p.exponent])
    if type(v) is float:
        return dict(kind='float8', bits=struct.pack('>d', v).hex())
    return dict(kind=type(v).__name__, value=v)

assert len(MANIFEST['cases']) == 14
assert {p.name for p in (ACTUAL/'raw').iterdir()} == {str(i).zfill(2) for i in range(14)}
report = json.loads((ACTUAL/'report.json').read_bytes())
exact(pickle.loads((ACTUAL/'report-first.pickle').read_bytes()), report)
assert [(r['ruleId'], r['caseId']) for r in report['results']] == [
    (r['ruleId'], r['caseId']) for r in MANIFEST['cases']]
diagnostics = json.loads((ACTUAL/'diagnostics.json').read_bytes())
for i, row in enumerate(MANIFEST['cases']):
    folder = ACTUAL/'raw'/str(i).zfill(2)
    expected, expected_sql = authority(row['expected']), authority(row['expectedSQL'])
    request = authority(row['request'])
    response = json.loads((folder/'raw-return.json').read_bytes())
    exact(response, expected)
    exact(pickle.loads((folder/'raw-return.pickle').read_bytes()), response)
    sql = json.loads((folder/'raw-sql.json').read_bytes())
    exact(sql, expected_sql)
    rows = pickle.loads((folder/'raw-sql.pickle').read_bytes())
    assert type(rows) is list and all(type(r) is tuple for r in rows)
    exact([[wire(v) for v in r] for r in rows], sql['rows'])
    selected = json.loads((folder/'selected-sql.json').read_bytes())
    query = CONTEXT/'packages/sql/utility_si/rules'/(row['ruleId'].split('.')[-1]+'.sql')
    assert selected['sql'].encode() == query.read_bytes()
    # The frozen14 use defaults: 18MJ / 3.6MJ = exact5kWh; monthly exact10%.
    assert request['parameters'] == {}
    threshold = 5.0 if 'interval' in row['ruleId'] else 10.0
    exact(selected['params'], {'threshold': wire(float(threshold))})
    assert json.loads((folder/'comparison.json').read_bytes()) == {'differences': []}
    assert report['results'][i]['level'] == 1 and report['results'][i]['pass'] is True
    assert report['results'][i]['differences'] == []
    exact(diagnostics[i], dict(ruleId=row['ruleId'], caseId=row['caseId'], response=response))

checked = 0
for name in ['custody', 'installed-custody']:
    before = json.loads((BASE/f'before-{name}.json').read_bytes())
    after = json.loads((BASE/f'after-{name}.json').read_bytes())
    assert before['zeroDrift'] and after['zeroDrift'] and not before['drift'] and not after['drift']
    exact(before['actual'], after['actual'])
    groups = [(None, after['actual'])] if name == 'custody' else [
        (Path(PLAN['installedRoots'][key]), value) for key, value in after['actual'].items()]
    for root, members in groups:
        if root is not None:
            assert {str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()} == set(members)
        for name, expected in members.items():
            path = Path(name) if root is None else root/name
            raw = path.read_bytes()
            assert len(raw) == expected['bytes'] and hashlib.sha256(raw).hexdigest() == expected['sha256'], path
            assert stat.S_IMODE(path.stat().st_mode) == expected['mode'], path
            checked += 1
terminal = json.loads((BASE/'terminal.json').read_bytes())
assert terminal['pass'] is True
assert terminal['firstError'] is None and terminal['stopExit'] == 0 and terminal['ownedPidAbsent']
assert not terminal['installedDrift'] and not terminal['inputDrift']
assert not (BASE/'db/postmaster.pid').exists()
receipt = dict(result='PASS', wholeAggregateResults=14, wholeTypedSQLResults=14,
    rawPickleToJSONStrictTypesAndBinary64=True, independentlyCheckedSQLQueriesAndParameters=True,
    closedOrderedMembership=True, currentSourceRuntimeAndFourOwnerFilesChecked=checked,
    allCurrentBytesModesAndMembershipUnchanged=True, ownedPGStopped=True,
    newScientificCalls=0, corpusDigest=report['corpusDigest'],
    reportSHA256=hashlib.sha256((ACTUAL/'report.json').read_bytes()).hexdigest())
Path(__file__).with_name('receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps(receipt))
