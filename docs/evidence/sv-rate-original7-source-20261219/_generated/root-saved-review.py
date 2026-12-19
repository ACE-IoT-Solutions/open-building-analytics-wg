"""Verify documentation custody bytes without loading a pickle or evaluator."""
from pathlib import Path
import gzip
import hashlib
import json
import stat

P = Path('/tmp/oba-sv-rate-original7-evidence-proposal-20261219-final1')
R = Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
D = Path('docs/evidence/sv-rate-original7-source-20261219')
BASE = P / 'overlay' / D
S = Path('/tmp/oba-openfdd-sensor-reference-first-20261217')
Q = Path('/tmp/oba-root-resume-review-20261219')
EXTERNAL = {
    'parent-primitive-review.py': Q / 'sv_rate_source7_saved_body_review.py',
    'parent-primitive-receipt.json': Q / 'sv-rate-source7-body-receipt.json',
    'original-source-manifest.json': S / 'source-closure-corrected1-MANIFEST.json',
    'original-dependency-manifest.json': S / 'dependency-MANIFEST.json',
    'original-dependency-provenance.json': S / 'dependency-provenance.json',
    'original-preflight-receipt.json': S / 'import-source-plus-dynamic1-first/complete.json',
    'original-qualification-receipt.json': S / 'QUALIFICATION-RECEIPT.json',
    'original-runtime-binaries.json': S / 'runtime-binaries-before.json',
    'original-runtime-origins.json': S / 'actual-loaded-module-file-pins.json',
    'pack-recipe.py': P / 'pack_evidence.py',
    'Root-scoped-acceptance.json': Q / 'ROOT-SV-RATE-ORIGINAL7-AUTHORITY-ACCEPTANCE.json',
}
def sha(body):
    return hashlib.sha256(body).hexdigest()

def safe(name):
    path = Path(name)
    assert not path.is_absolute() and '..' not in path.parts
    return path

assert sha((P / 'MANIFEST.json').read_bytes()) == '8c2fab7b7bfbcb2a9c32264e59ae59064f45a3ea1d6e8cd34a5f67589d0378ed'
for row in json.loads((P / 'MANIFEST.json').read_bytes())['files']:
    raw = (P / safe(row['path'])).read_bytes()
    assert len(raw) == row['bytes'] and sha(raw) == row['sha256']
proposal = json.loads((P / 'INTEGRATION-PROPOSAL.json').read_bytes())
assert sha((P / 'INTEGRATION-PROPOSAL.json').read_bytes()) == 'f0ae863018428935103db54c711296b94efd56f010bfdb157559c5160d325349'
assert len(proposal['files']) == 481
for row in proposal['files']:
    path = safe(row['path'])
    assert path.is_relative_to(D) and row['operation'] == 'add' and row['beforeSha256'] is None
    assert not (R / path).exists()
    body = (P / 'overlay' / path).read_bytes()
    assert len(body) == row['bytes'] and sha(body) == row['sha256']
actual = {str(p.relative_to(P / 'overlay')) for p in (P / 'overlay').rglob('*') if p.is_file()}
assert actual == {row['path'] for row in proposal['files']}
index = json.loads((BASE / '_generated/index.json').read_bytes())
objects = {}
for key, row in index['objects'].items():
    raw = (BASE / safe(row['path'])).read_bytes()
    assert len(raw) == row['gzipBytes'] and sha(raw) == row['gzipSHA256']
    body = gzip.decompress(raw)
    assert len(body) == row['bytes'] and sha(body) == key
    objects[key] = body
seen = set()
counts = {}
for row in index['logicalMembers']:
    owner, name = row['owner'], row['path']
    assert (owner, name) not in seen
    seen.add((owner, name))
    source = EXTERNAL[name] if owner == 'external-references' else Path(index['owners'][owner]) / safe(name)
    info = source.lstat()
    assert stat.S_IMODE(info.st_mode) == row['mode']
    if row['kind'] == 'directory':
        assert stat.S_ISDIR(info.st_mode)
    else:
        assert row['kind'] == 'file' and stat.S_ISREG(info.st_mode)
        assert source.read_bytes() == objects[row['sha256']]
        assert row['object'] == index['objects'][row['sha256']]['path']
        assert len(objects[row['sha256']]) == row['bytes']
    counts[owner] = counts.get(owner, 0) + 1
for owner, root in index['owners'].items():
    root = Path(root)
    actual = {'.'} | {str(p.relative_to(root)) for p in root.rglob('*')}
    assert actual == {name for own, name in seen if own == owner}
receipt = json.loads((BASE / '_generated/receipt.json').read_bytes())
assert receipt['logicalMembers'] == len(seen) == 1333
assert receipt['uniqueObjects'] == len(objects) == 476
assert receipt['indexSHA256'] == sha((BASE / '_generated/index.json').read_bytes())
assert receipt['authoritySHA256'] == sha((BASE / '_generated/authority.json').read_bytes())
out = {'pass': True, 'proposalSHA256': sha((P / 'INTEGRATION-PROPOSAL.json').read_bytes()),
       'files': 481, 'logicalMembers': len(seen), 'uniqueObjects': len(objects),
       'allDecodedObjectsEqualCompleteOriginalOwnerInventories': True, 'owners': counts,
       'pickleOrCandidateImports': 0, 'scientificCalls': 0, 'RootWrites': 0}
(Q / 'sv-rate-evidence-saved-receipt.json').write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out))
