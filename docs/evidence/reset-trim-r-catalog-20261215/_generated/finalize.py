"""Verify actual external receipts; never fabricate package manifests or runtime outputs."""
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
EVIDENCE = Path(__file__).resolve().parents[1]
PROOF = Path('/tmp/oba-reset-trim-r-catalog-proof-20261215')
BASELINE = Path('/tmp/oba-vpacc-r-catalog-proof-20261215')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


sys.path.insert(0, str(ROOT))
from conformance.provenance import corpus_digest  # noqa: E402

expected_digest = corpus_digest(ROOT, 'r')
summary = {}
locations = {}
for kind, version in [('current', '4.6.2'), ('previous', '4.5.3')]:
    directory = PROOF / kind
    report = json.loads((directory / 'results.json').read_text())
    observed = json.loads((directory / 'observed.json').read_text())
    catalog = json.loads((directory / 'external-catalog.json').read_text())
    assert report['language'] == 'r'
    assert report['corpusDigest'] == catalog['corpusDigest'] == expected_digest
    assert len(report['results']) == len(observed) == 1418
    assert all(x['pass'] and x['level'] == 2 for x in report['results'])
    assert all(version in x['runtimeVersion'] for x in report['results'])
    assert (directory / 'observed.json').read_bytes() == (BASELINE / kind / 'observed.json').read_bytes()
    assert (directory / 'source-manifest.json').read_bytes() == (ROOT / 'packages/r/inst/source-manifest.json').read_bytes()
    manifest = json.loads((directory / 'source-manifest.json').read_text())
    old = json.loads((BASELINE / kind / 'source-manifest.json').read_text())
    assert manifest['functions'] == old['functions']
    assert catalog['metadataCards'] == 112 and catalog['actualNativeRules'] == 31
    assert len(catalog['cards']) == 112
    assert '[ FAIL 0 | WARN 0 | SKIP 0 | PASS 575 ]' in (directory / 'tests-lint.log').read_text()
    assert 'No lints found.' in (directory / 'tests-lint.log').read_text()
    assert 'Status: OK' in (directory / 'check.log').read_text()
    assert '44 classifiers + 25 stages passed' in (directory / 'utilities.log').read_text()
    assert '8 mismatches rejected' in (directory / 'provenance-negative.log').read_text()
    receipts = {}
    for path in sorted(directory.iterdir()):
        if not path.is_file():
            continue
        receipts[path.name] = {'externalPath': str(path), 'sha256': sha(path), 'bytes': path.stat().st_size}
        # Reports, output captures, source tarballs and manifests stay outside the checkout.
        if path.suffix in {'.log', '.csv'} or path.name.endswith('-inspect.json'):
            target = EVIDENCE / '_generated' / kind / (path.name + '.gz')
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(gzip.compress(path.read_bytes(), mtime=0))
            locations[str(target.relative_to(EVIDENCE))] = receipts[path.name]
    summary[kind] = {
        'runtime': version, 'tests': 575, 'warnings': 0, 'skips': 0,
        'metadataCards': 112, 'nativeRules': 31, 'freshLevel2Cases': 1418,
        'canonicalCases': sum(not x['ruleId'].startswith('openfdd.') for x in report['results']),
        'sourceCases': sum(x['ruleId'].startswith('openfdd.') for x in report['results']),
        'allPass': True, 'corpusDigest': expected_digest,
        'sourceManifestSha256': sha(directory / 'source-manifest.json'),
        'observedSha256': sha(directory / 'observed.json'),
        'baselineFullObservedBytesExact': True, 'nativeFunctionManifestUnchanged': True,
        'cmdCheck': 'Status: OK', 'externalInstalledPackage': catalog['installedPackage'],
        'externalReceipts': receipts,
    }
assert (PROOF / 'current/observed.json').read_bytes() == (PROOF / 'previous/observed.json').read_bytes()
assert (PROOF / 'current/source-manifest.json').read_bytes() == (PROOF / 'previous/source-manifest.json').read_bytes()
frozen = json.loads((EVIDENCE / '_generated/frozen-snapshot.json').read_text())
changed = [name for name, digest in frozen['files'].items()
           if '__pycache__' not in Path(name).parts and sha(ROOT / name) != digest]
bound_prefixes = ("packages/r/", "rules/", "spec/", "classifiers/",
                  "docs/evidence/vpacc-rich-hand-contracts/",
                  "docs/evidence/vpacc-rich-supplement/")
bound_helpers = {"conformance/provenance.py", "conformance/results.schema.json",
                 "conformance/aircx.py", "conformance/economizer.py",
                 "conformance/vpacc.py", "conformance/reset_trim.py"}
bound_changes = [name for name in changed
                 if name.startswith(bound_prefixes) or name in bound_helpers]
assert not bound_changes, bound_changes
receipt = {
    'scope': 'R catalog/payload acceptance only; no R RESET/TRIM kernel or capability added.',
    'currentPrevious': summary, 'rootRCorpusDigest': expected_digest,
    'rootRBoundSourceSnapshotStable': True, 'ancillaryConformanceTestDrift': changed,
    'crossRuntimeFullObservedBytesExact': True,
    'crossRuntimeSourceManifestBytesExact': True,
    'reportAuthority': 'Fresh installed R output reports remain external; Root owns canonical final regeneration.',
    'limitations': 'R remains31native rules/1418cases. RESET/TRIM is Python/Rust only. No full workplan completion claim.',
}
(EVIDENCE / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
(EVIDENCE / '_generated/lossless-locations.json').write_text(json.dumps(locations, indent=2) + '\n')
print(json.dumps({k: {n: v for n, v in x.items() if n != 'externalReceipts'} for k, x in summary.items()}, indent=2))
