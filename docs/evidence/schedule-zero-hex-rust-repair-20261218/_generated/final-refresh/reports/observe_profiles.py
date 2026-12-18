"""Capture actual Rust profile process outputs before unchanged parsing/comparison."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path('/tmp/oba-native-profiles-sql-portal-integration-20261216').resolve()
OUT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
from conformance import chilled_water, condenser_water, minimum_oa, profile_runner
from conformance.profiles import (
    CHILLED_WATER, CONDENSER_WATER, MINIMUM_OA, SZVAV, membership, profile_digest,
)

CLI = ROOT / 'target/debug/oba-cli'
PROFILES = [('szvav', SZVAV, 253), ('oa1', MINIMUM_OA, 101),
            ('chw1', CHILLED_WATER, 66), ('cw3', CONDENSER_WATER, 21)]
OWNERS = {module.run.__code__ for module in
          [profile_runner, minimum_oa, chilled_water, condenser_water]}
current = None
captured = 0
compared = 0
metadata = 0


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    with path.open('x', encoding='ascii') as stream:
        json.dump(value, stream, ensure_ascii=True, allow_nan=False, indent=2)
        stream.write('\n')


freeze = {'observerSha256': sha(Path(__file__)), 'binarySha256': sha(CLI), 'profiles': []}
for slug, profile, count in PROFILES:
    manifest, ref = membership(ROOT, profile)
    assert len(manifest['cases']) == count
    freeze['profiles'].append(dict(slug=slug, profile=profile, count=count,
        membership=ref, digest=profile_digest(ROOT, 'rust', profile),
        identities=[(row['ruleId'], row['caseId']) for row in manifest['cases']]))
save(OUT / 'profiles-before.json', freeze)


def observe(frame, event, result):
    global captured, compared, metadata
    if current is None or frame.f_back is None or frame.f_back.f_code not in OWNERS:
        return
    if frame.f_code is subprocess.run.__code__ and event == 'return' and result is not None:
        if not isinstance(result.args, list) or result.args[0] != str(CLI):
            return
        is_case = result.args[1] != 'profile-metadata'
        folder = current / (f'raw-{captured:03}' if is_case else f'metadata-{metadata:03}')
        folder.mkdir()
        for name in ['stdout', 'stderr']:
            value = getattr(result, name)
            (folder / (name + '.bin')).write_bytes(value.encode() if isinstance(value, str) else value)
        save(folder / 'process.json', dict(argv=result.args, exit=result.returncode))
        if is_case:
            captured += 1
        else:
            metadata += 1
    if frame.f_code.co_name == 'compare' and event == 'return':
        compared += 1
        if result:
            save(current / 'first-comparison-failure.json', result)
            raise RuntimeError('First profile mismatch; raw process result already retained')


for (slug, profile, count), before in zip(PROFILES, freeze['profiles'], strict=True):
    current = OUT / (slug + '-rust')
    current.mkdir()
    captured = compared = metadata = 0
    sys.setprofile(observe)
    try:
        report, diagnostics = profile_runner.run(ROOT, profile, 'rust', rust_cli=CLI)
    finally:
        sys.setprofile(None)
        save(current / 'capture-counts.json', dict(rawProcesses=captured, comparisons=compared,
                                                  metadataProcesses=metadata))
    save(current / 'report.json', report)
    save(current / 'diagnostics.json', diagnostics)
    assert captured == compared == len(report['results']) == count
    assert all(row['pass'] and not row['differences'] for row in report['results'])
    assert report['corpusDigest'] == before['digest'] == profile_digest(ROOT, 'rust', profile)
    assert {(r['ruleId'], r['caseId']) for r in report['results']} == set(map(tuple, before['identities']))
    save(current / 'complete.json', dict(cases=count, rawBeforeCompare=True, sourceUnchanged=True))
    print(slug, count, 'PASS', flush=True)
assert sha(CLI) == freeze['binarySha256']
