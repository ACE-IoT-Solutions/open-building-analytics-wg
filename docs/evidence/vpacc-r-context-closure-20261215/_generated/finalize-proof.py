"""Verify fresh actual runtime receipts and archive complete evidence losslessly."""
from pathlib import Path
import collections
import gzip
import hashlib
import json
import runpy
import shutil
import subprocess

ROOT = Path('/tmp/oba-vpacc-native-production-20261215')
OUT = Path('/tmp/oba-vpacc-r-context-closure-20261215')
DOC = ROOT / 'docs/evidence/vpacc-r-context-closure-20261215'
digest = runpy.run_path(str(ROOT / 'conformance/provenance.py'))['corpus_digest'](ROOT, 'r')
summaries = {}
observed = {}
for name, version in [('current', '4.6.2'), ('previous', '4.5.3')]:
    folder = OUT / name
    report = json.loads((folder / 'results.json').read_text())
    actual = json.loads((folder / 'observed.json').read_text())
    baseline = json.loads((ROOT / 'docs/evidence/vpacc-r-catalog-20261215/_generated' / name / 'observed.json').read_text())
    assert len(report['results']) == len(actual) == 1418
    assert len({(r['ruleId'], r['caseId']) for r in report['results']}) == 1418
    assert len({r['ruleId'] for r in report['results']}) == 31
    assert all(r['pass'] and r['level'] == 2 and not r['differences'] for r in report['results'])
    assert report['corpusDigest'] == digest
    assert actual == baseline
    assert version in (folder / 'runtime.log').read_text()
    assert 'PASS 565' in (folder / 'tests-lint.log').read_text()
    assert 'No lints found' in (folder / 'tests-lint.log').read_text()
    assert 'Status: OK' in (folder / 'check.log').read_text()
    assert '8 mismatches rejected' in (folder / 'provenance-negative.log').read_text()
    assert (folder / 'source-manifest.json').read_bytes() == (ROOT / 'packages/r/inst/source-manifest.json').read_bytes()
    container = json.loads((folder / 'container-inspect.json').read_text())[0]
    assert container['HostConfig']['NetworkMode'] == 'none' and not container['Mounts']
    assert container['HostConfig']['Memory'] == 3 * 1024**3
    assert container['HostConfig']['CpuPeriod'] == 100000
    assert container['HostConfig']['CpuQuota'] == 200000
    counts = collections.Counter('source' if r['ruleId'].startswith('openfdd.') else 'canonical' for r in report['results'])
    assert counts == {'source': 413, 'canonical': 1005}
    summaries[name] = {'runtime': version, 'corpusDigest': digest, 'freshLevel2Cases': 1418, 'canonical': 1005, 'source': 413, 'testAssertions': 565, 'lint': 'No lints found', 'cmdCheck': 'Status: OK', 'fullObservedOutputsEqualPriorPinnedRuntime': True, 'sourceManifestByteExact': True, 'observedSha256': hashlib.sha256((folder / 'observed.json').read_bytes()).hexdigest()}
    summaries[name]['derivedImageId'] = json.loads((folder / 'image-inspect.json').read_text())[0]['Id']
    summaries[name]['isolation'] = {'cpus': 2, 'memoryBytes': 3 * 1024**3, 'network': 'none', 'mounts': []}
    observed[name] = actual
assert observed['current'] == observed['previous']
proof = json.loads((OUT / 'context-proof.json').read_text())
failed = json.loads((OUT / 'first-failed-ci-r.json').read_text())
assert failed['corpusDigest'] == proof['proof'][0]['contextDigest']
assert len(failed['results']) == 1418 and all(row['pass'] for row in failed['results'])
receipt = {'sourceHead': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(), 'scope': 'Correct isolated R check context and reject incomplete copied conformance inputs before container build.', 'ciRun': 49644263166, 'firstFailedJob': 152915243514, 'contextProof': proof, 'runtimes': summaries, 'crossRuntimeFullObservedOutputsExact': True, 'nativeRBehaviorChanged': False, 'vpaccRCapability': 'not_implemented', 'acceptanceFailures': [], 'reportAuthority': 'Both reports and full outputs freshly produced by actual check.sh in pinned R containers; earlier reports used only for regression comparison.'}
DOC.mkdir(parents=True, exist_ok=True)
receipt['firstFailureArtifact'] = json.loads((OUT / 'first-failed-ci-r-match.json').read_text())
shutil.copy2(OUT / 'README.md', DOC / 'README.md')
(OUT / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
for path in sorted(OUT.rglob('*')):
    if not path.is_file():
        continue
    relative = path.relative_to(OUT)
    dest = DOC / '_generated' / relative
    dest.parent.mkdir(parents=True, exist_ok=True)
    if path.stat().st_size > 100000:
        dest = dest.with_suffix(dest.suffix + '.gz')
        with dest.open('wb') as stream:
            with gzip.GzipFile(filename='', mode='wb', fileobj=stream, mtime=0) as compressed:
                compressed.write(path.read_bytes())
        assert gzip.decompress(dest.read_bytes()) == path.read_bytes()
    else:
        shutil.copy2(path, dest)
(DOC / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
manifest = [{'path': p.relative_to(DOC).as_posix(), 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(DOC.rglob('*')) if p.is_file() and p.name != 'manifest.json']
(DOC / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps(receipt, indent=2))
