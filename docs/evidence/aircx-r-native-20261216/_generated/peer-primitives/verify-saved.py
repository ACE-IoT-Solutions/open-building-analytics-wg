import hashlib
import json
from pathlib import Path
import tarfile

ROOT = Path('/tmp/oba-aircx-r-peer-repair-proof-20261217')
FAMILIES = {
    'clock': Path('/tmp/oba-aircx-r-full-subject-clock-20261217'),
    'enum': Path('/tmp/oba-aircx-r-proof-enum-20261217'),
}
results = []
for family, base in FAMILIES.items():
    controls = json.loads((base / 'first/controls.json').read_text())
    cases = controls['cases']
    routes = controls['routes']
    pairs = [(c, route) for c in cases for route in
             (routes[c['kind']] if isinstance(routes, dict) else routes)]
    expected = [(c['id'], route) for c, route in pairs]
    assert len(expected) == len(set(expected))
    arms = ['corrected-current', 'corrected-previous'] if family == 'clock' else [
        'corrected-carrier-current', 'corrected-previous']
    for arm in arms:
        path = base / f'{arm}-actual.jsonl'
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        assert [(r['id'], r['route']) for r in rows] == expected
        for row, (case, _) in zip(rows, pairs, strict=True):
            assert row['pass'] is True
            assert row['expected'] == case['expected'] == row['actual']
            if family == 'clock':
                assert row['codepoints'] == [ord(c) for c in case['text']]
            else:
                assert row['input'] == case['values']
        results.append({'family': family, 'arm': arm, 'routes': len(rows),
                        'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
    partials = [('first', 17 if family == 'clock' else 1)]
    if family == 'enum':
        partials.append(('corrected-current', 6))
    for arm, count in partials:
        rows = [json.loads(line) for line in
                (base / f'{arm}-actual.jsonl').read_text().splitlines()]
        assert len(rows) == count
        assert all(row['pass'] for row in rows[:-1]) and rows[-1]['pass'] is False
        results.append({'family': family, 'partial': arm, 'records': count,
                        'last': rows[-1], 'classification':
                        'driver carrier error' if arm == 'corrected-current' else
                        'original source mismatch'})
ledger = []
archive = ROOT / 'peer-primitives.tar.gz'
assert not archive.exists()
with tarfile.open(archive, 'w:gz') as out:
    for label, base in {**FAMILIES, 'static': Path(
            '/tmp/oba-aircx-r-peer-repair-static-20261217')}.items():
        for path in sorted(base.rglob('*')):
            if not path.is_file():
                continue
            assert not path.is_symlink()
            member = f'{label}/{path.relative_to(base).as_posix()}'
            data = path.read_bytes()
            ledger.append({'path': member, 'size': len(data),
                           'sha256': hashlib.sha256(data).hexdigest()})
            out.add(path, arcname=member, recursive=False)
    out.add(__file__, arcname='verify-saved.py')
    data = Path(__file__).read_bytes()
    ledger.append({'path': 'verify-saved.py', 'size': len(data),
                   'sha256': hashlib.sha256(data).hexdigest()})
with tarfile.open(archive, 'r:gz') as src:
    members = src.getmembers()
    assert len(members) == len(ledger)
    actual = {m.name: m for m in members}
    assert len(actual) == len(members)
    for row in ledger:
        member = actual[row['path']]
        assert member.isfile() and not member.name.startswith('/')
        assert '..' not in Path(member.name).parts
        body = src.extractfile(member).read()
        assert len(body) == row['size']
        assert hashlib.sha256(body).hexdigest() == row['sha256']
(ROOT / 'members.json').write_text(json.dumps(ledger, indent=2) + '\n')
receipt = {'scope': 'saved-only primitive evidence; no evaluator or package replay',
           'sourceFixes': ['a1e43bee9ca9f10439d1719b2cbb11826caa9ebf',
                           'f80bad8c56e433ef78d2289528dbc807ed1f2815'],
           'controlsFrozenBeforeProbe': ['33d0821ee1b3cb71770e40f9810e16fa5a8c29d7',
                                        'a8f58effc8596572552bf39272873ebf9c83b4e7'],
           'results': results, 'archive': archive.name,
           'archiveBytes': archive.stat().st_size,
           'archiveSha256': hashlib.sha256(archive.read_bytes()).hexdigest(),
           'members': len(ledger),
           'memberLedgerSha256': hashlib.sha256((ROOT / 'members.json').read_bytes()).hexdigest()}
(ROOT / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps({'PASS': True, 'members': len(ledger),
                  'archiveBytes': archive.stat().st_size}))
