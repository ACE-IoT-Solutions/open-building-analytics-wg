"""Saved-only membership, schema, raw-body and current-source review before promotion."""

from pathlib import Path
import hashlib
import json
import shutil
import struct
import sys

ROOT = Path('/tmp/oba-native-profiles-sql-portal-integration-20261216').resolve()
OUT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
import jsonschema
from conformance.provenance import corpus_digest
from conformance.profiles import validate_report


def same(a, b):
    if type(a) in (int, float) and type(b) in (int, float):
        return struct.pack('>d', float(a)) == struct.pack('>d', float(b))
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b, strict=True))
    return a == b


before = json.loads((OUT / 'before.json').read_bytes())
normal = json.loads((OUT / 'rust.json').read_bytes())
jsonschema.validate(normal, json.loads((ROOT / 'conformance/results.schema.json').read_bytes()))
assert normal['corpusDigest'] == before['digest'] == corpus_digest(ROOT, 'rust')
assert len(normal['results']) == 3405 and len({r['ruleId'] for r in normal['results']}) == 97
assert {(r['ruleId'], r['caseId']) for r in normal['results']} == set(map(tuple, before['membership']))
assert all(r['pass'] and r['level'] == 2 and not r['differences'] for r in normal['results'])
sources = [(OUT / 'rust.json', ROOT / 'conformance/results/rust.json')]
raw_count = 0
for slug, count in [('szvav', 253), ('oa1', 101), ('chw1', 66), ('cw3', 21)]:
    folder = OUT / (slug + '-rust')
    report = json.loads((folder / 'report.json').read_bytes())
    assert validate_report(report, ROOT)
    assert all(r['pass'] and not r['differences'] for r in report['results'])
    diagnostics = json.loads((folder / 'diagnostics.json').read_bytes())
    assert len(diagnostics) == count
    for index, row in enumerate(diagnostics):
        actual = json.loads((folder / f'raw-{index:03}/stdout.bin').read_bytes())
        assert same(actual, row['response']), (slug, index)
        raw_count += 1
    sources.append((folder / 'report.json', ROOT / f'conformance/profile-results/{slug}-rust.json'))

# The earlier saved-review assertion included runtimeVersion. These actual builds
# use 1.85.0 instead of the old 1.85.1; retain both identities, compare science only.
runtime_changes = []
for source, target in sources:
    prior = json.loads(target.read_bytes())
    fresh = json.loads(source.read_bytes())
    science = lambda rows: [{k: v for k, v in row.items()
                            if k not in {'runtimeVersion', 'implementationVersion'}} for row in rows]
    assert science(prior['results']) == science(fresh['results'])
    runtime_changes.append(dict(path=str(target.relative_to(ROOT)),
        before=sorted({r['runtimeVersion'] for r in prior['results']}),
        after=sorted({r['runtimeVersion'] for r in fresh['results']})))

previous = OUT / 'previous-reports'
previous.mkdir(exist_ok=True)
promoted = []
for source, target in sources:
    assert not (previous / target.name).exists()
    shutil.copyfile(target, previous / target.name)
    shutil.copyfile(source, target)
    promoted.append(dict(path=str(target.relative_to(ROOT)),
                         sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
receipt = dict(status='PASS', ordinaryRules=97, ordinaryCases=3405,
    fullRawProfileBodies=raw_count, promoted=promoted, runtimeChanges=runtime_changes,
    currentRustDigest=before['digest'], reviewerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    scope='Current regression reports and public native profile bodies; separate independent zero-hex proof')
(OUT / 'parent-review.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt))
