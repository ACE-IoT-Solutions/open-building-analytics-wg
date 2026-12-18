"""Deferred once-only source-helper oracle launcher; no zone evaluator dispatch."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import check_packet, check_runtime, digest, save


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--packet', type=Path, required=True)
    parser.add_argument('--packet-sha256', required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    packet = args.packet.resolve(strict=True)
    if digest(packet / 'MANIFEST.json') != args.packet_sha256:
        raise RuntimeError('Reviewed packet digest mismatch')
    manifest = json.loads((packet / 'MANIFEST.json').read_bytes())
    before = check_packet(packet, manifest)
    if before['mismatches']:
        raise RuntimeError('Reviewed packet custody mismatch')
    if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise RuntimeError('Launcher requires-I-S-B')
    if args.out.exists():
        raise FileExistsError('Refuse existing or partial output')
    args.out.mkdir()
    (args.out / 'tmp').mkdir()
    save(args.out / 'packet-before.json', before)
    ref = json.loads((packet / 'RUNTIME.json').read_bytes())
    env = {'HOME': '/Users/acedrew', 'PATH': '/usr/bin:/bin', 'TZ': 'UTC', 'LC_ALL': 'C',
           'LANG': 'C', 'PYTHONTZPATH': ref['tzif'], 'PYTHONHASHSEED': '0',
           'PYTHONNOUSERSITE': '1', 'PYTHONDONTWRITEBYTECODE': '1',
           'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1', 'MKL_NUM_THREADS': '1',
           'NUMEXPR_NUM_THREADS': '1', 'VECLIB_MAXIMUM_THREADS': '1',
           'TMPDIR': str(args.out / 'tmp')}
    code = None
    success = False
    try:
        actual = check_runtime(ref)
        save(args.out / 'runtime-files-before.json', actual)
        if actual['mismatches']:
            raise RuntimeError('Pinned runtime custody mismatch')
        argv = [ref['interpreter'], '-I', '-S', '-B', str(packet / 'actors/worker.py'),
                '--packet', str(packet), '--out', str(args.out)]
        save(args.out / 'command.json', {'argv': argv, 'cwd': str(args.out), 'environment': env,
                                        'scope': '2 upstream formula helpers,20 fresh points; no zone rule'})
        with (args.out / 'worker.stdout').open('xb') as stdout, (args.out / 'worker.stderr').open('xb') as stderr:
            child = subprocess.Popen(argv, cwd=args.out, env=env, stdout=stdout, stderr=stderr)
            save(args.out / 'process.json', {'pid': child.pid})
            print(json.dumps({'pid': child.pid, 'out': str(args.out)}), flush=True)
            code = child.wait()
            stdout.flush()
            stderr.flush()
            os.fsync(stdout.fileno())
            os.fsync(stderr.fileno())
        save(args.out / 'exit.json', {'exit': code})
        if code != 0:
            raise RuntimeError('First actual worker failure; no retry')
        success = True
    except BaseException as error:
        save(args.out / 'launcher-failure.json', {'class': type(error).__name__, 'message': str(error)})
        raise
    finally:
        post = {}
        for name, operation in [('packet', lambda: check_packet(packet, manifest)),
                                ('runtime', lambda: check_runtime(ref))]:
            try:
                result = operation()
                save(args.out / (name + '-after.json'), result)
                post[name] = {'equal': not result['mismatches']}
            except BaseException as error:
                post[name] = {'equal': False, 'errorClass': type(error).__name__, 'message': str(error)}
        save(args.out / 'post-custody.json', post)
        if not all(row['equal'] for row in post.values()):
            raise RuntimeError('Actual post-custody drift')
    if success:
        save(args.out / 'complete.json', {'workerExit': code, 'formulaObservations': 40,
                                         'helperEntries': 2, 'zoneEvaluations': 0})


if __name__ == '__main__':
    main()
