"""UNEXECUTED later saved-only custody; stdlib only, never unpickle/import helper."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path


def save(path, value):
    data = (json.dumps(value, indent=2, ensure_ascii=True, allow_nan=False) + '\n').encode()
    with path.open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def observe(rows):
    actual = []
    mismatches = []
    for row in rows:
        path = Path(row['path'])
        try:
            value = {'path': str(path), 'bytes': path.stat().st_size, 'sha256': sha(path),
                     'mode': path.stat().st_mode & 0o777,
                     'symlinkTarget': str(path.readlink()) if path.is_symlink() else None}
            actual.append(value)
            if any(value[key] != row[key] for key in value if key != 'path'):
                mismatches.append(str(path))
        except OSError as error:
            actual.append({'path': str(path), 'errorClass': type(error).__name__, 'message': str(error)})
            mismatches.append(str(path))
    return {'actual': actual, 'mismatches': mismatches}


def inventory(reference):
    observed = {}
    for name, row in reference['inventories'].items():
        base = Path(row['root'])
        members = sorted(str(p.relative_to(base)) for p in base.rglob('*') if p.is_file())
        observed[name] = {'members': members, 'equal': members == sorted(row['members'])}
    return observed


def packet_rows(packet):
    manifest = json.loads((packet / 'MANIFEST.json').read_bytes())
    return [{'path': str(packet / r['relative']), 'bytes': r['bytes'], 'sha256': r['sha256'],
             'mode': r['mode'], 'symlinkTarget': None} for r in manifest['files']]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--proposal', type=Path, required=True)
    parser.add_argument('--proposal-sha256', required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    proposal = args.proposal.resolve(strict=True)
    if sha(proposal / 'MANIFEST.json') != args.proposal_sha256:
        raise RuntimeError('Unreviewed closure proposal')
    own = json.loads((proposal / 'MANIFEST.json').read_bytes())
    rows = [{'path': str(proposal / r['relative']), 'bytes': r['bytes'], 'sha256': r['sha256'],
             'mode': r['mode'], 'symlinkTarget': None} for r in own['files']]
    initial = observe(rows)
    if initial['mismatches']:
        raise RuntimeError('Closure source/input proposal differs')
    if args.out.exists():
        raise FileExistsError('Refuse existing/partial later-custody output')
    args.out.mkdir()
    save(args.out / 'sequence.json', {
        'observationStartedUTC': datetime.now(timezone.utc).isoformat(),
        'sequence': 'LATER saved-only custody after original launcher1/worker0',
        'historicalMissingSnapshotReconstructed': False, 'helperCalls': 0,
        'proposal': initial})
    ref = json.loads((proposal / 'CLOSURE-INPUTS.json').read_bytes())
    runtime = json.loads((proposal / 'RUNTIME.json').read_bytes())
    packet = Path(ref['actorPacket'])
    failed = Path(ref['failedEpoch'])
    groups = {'runtime': runtime['files'], 'actor': packet_rows(packet) + [ref['actorManifest']], 'saved': ref['rawFiles']}
    complete = False
    try:
        for name, reference in groups.items():
            actual = observe(reference)
            save(args.out / (name + '-LATER-before.json'), actual)
            if actual['mismatches']:
                raise RuntimeError('Changed later-custody input: ' + name)
        actual_inventory = inventory(runtime)
        save(args.out / 'runtime-inventory-LATER-before.json', actual_inventory)
        if not all(r['equal'] for r in actual_inventory.values()):
            raise RuntimeError('Later runtime inventory differs')
        if sha(packet / 'MANIFEST.json') != ref['actorManifestSHA256']:
            raise RuntimeError('Actor manifest changed')
        members = sorted(str(p.relative_to(failed)) for p in failed.rglob('*') if p.is_file())
        save(args.out / 'failed-epoch-members.json', {'actual': members, 'expected': ref['failedEpochMembers']})
        if members != ref['failedEpochMembers'] or (failed / 'complete.json').exists():
            raise RuntimeError('Original failed epoch mutated/promoted')
        post = json.loads((failed / 'post-custody.json').read_bytes())
        if post['runtime'].get('equal') is not False or post['runtime'].get('errorClass') != 'FileExistsError':
            raise RuntimeError('Original failed post-custody not preserved')
        if json.loads((failed / 'exit.json').read_bytes())['exit'] != 0:
            raise RuntimeError('Saved worker exit differs')
        before = json.loads((failed / 'runtime-before.json').read_bytes())
        after = json.loads((failed / 'runtime-after.json').read_bytes())
        policy = {key: before['state'][key] == after[key]
                  for key in ('numpyErrors', 'pandasOptions', 'warningFilters')}
        policy['origins'] = before['origins'] == after['origins']
        policy['guard'] = not after['guardEvents'] and not after['forbiddenLoaded']
        save(args.out / 'saved-worker-policy-review.json', policy)
        if not all(policy.values()):
            raise RuntimeError('Saved worker policy/origin drift')
        typed = []
        for name in ('dewpoint_c_from_db_rh', 'wetbulb_c_stull'):
            record = json.loads((failed / name / 'returned.json').read_bytes())
            counts = Counter(v['class'] for v in record['values'])
            typed.append({'entry': name, 'actual': record, 'classCounts': dict(counts),
                          'opaqueReturnSHA256': sha(failed / name / 'returned.pkl')})
            save(args.out / (name + '-saved-review.json'), typed[-1])
            if record['class'] != 'pandas.Series' or record['dtype'] != 'float64' or record['name'] is not None:
                raise RuntimeError('Saved result type differs')
            if (record['indexClass'] != 'pandas.RangeIndex' or record['index'] != list(range(20))
                    or record['indexName'] != 'oracle_row' or len(record['values']) != 20):
                raise RuntimeError('Saved result membership differs')
            for cell in record['values']:
                bits = int(cell['bits'], 16)
                exponent, fraction = (bits >> 52) & 0x7ff, bits & ((1 << 52) - 1)
                category = 'finite' if exponent != 0x7ff else 'NaN' if fraction else (
                    'negativeInfinity' if bits >> 63 else 'positiveInfinity')
                if category != cell['class']:
                    raise RuntimeError('Saved bit classification differs')
        complete = True
    except BaseException as error:
        save(args.out / 'closure-first-failure.json', {'class': type(error).__name__, 'message': str(error)})
        raise
    finally:
        post = {}
        for name, reference in groups.items():
            try:
                actual = observe(reference)
                save(args.out / (name + '-LATER-after.json'), actual)
                post[name] = not actual['mismatches']
            except BaseException as error:
                post[name] = {'errorClass': type(error).__name__, 'message': str(error)}
        actual_inventory = inventory(runtime)
        save(args.out / 'runtime-inventory-LATER-after.json', actual_inventory)
        post['inventories'] = all(r['equal'] for r in actual_inventory.values())
        save(args.out / 'later-post-custody.json', post)
        if not all(value is True for value in post.values()):
            raise RuntimeError('Later post-custody failure')
    if complete:
        save(args.out / 'later-closure-complete.json', {
            'observationEndedUTC': datetime.now(timezone.utc).isoformat(),
            'scope': 'LATER saved-only byte/policy/type custody, not original missing snapshot',
            'savedFormulaObservations': 40, 'newHelperCalls': 0,
            'originalLauncherExit': 1, 'originalWorkerExit': 0,
            'originalOuterEpochRemainsFailed': True})


if __name__ == '__main__':
    main()
