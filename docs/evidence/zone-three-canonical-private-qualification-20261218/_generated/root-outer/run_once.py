"""Root's metadata-checked single invocation; standard library only."""
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, data):
    with path.open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def document(path, value):
    save(path, (json.dumps(value, indent=2) + '\n').encode())


def main():
    packet, expected_sha, outer = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    manifest_bytes = (packet / 'MANIFEST.json').read_bytes()
    assert digest(manifest_bytes) == expected_sha
    members = json.loads(manifest_bytes)
    for rel, row in members.items():
        data = (packet / rel).read_bytes()
        assert len(data) == row['bytes'] and digest(data) == row['sha256'], rel
    inventory = json.loads((packet / 'PRECALL-INVENTORY.json').read_bytes())
    for name, row in inventory.items():
        path = Path(name)
        st = path.lstat()
        assert stat.S_IMODE(st.st_mode) == row['mode']
        assert stat.S_IFMT(st.st_mode) == row['kind']
        if path.is_symlink():
            assert os.readlink(path) == row['target']
            assert str(path.resolve()) == row['resolved']
            if 'targetSHA256' in row:
                assert digest(path.read_bytes()) == row['targetSHA256']
        elif path.is_file():
            data = path.read_bytes()
            assert len(data) == row['bytes'] and digest(data) == row['sha256'], name
    command = json.loads((packet / 'COMMAND.json').read_bytes())
    assert not Path(command['outputDirectory']).exists()
    assert not outer.exists()
    outer.mkdir()
    source = Path(__file__).read_bytes()
    save(outer / 'run_once.py', source)
    document(outer / 'prelaunch.json', dict(
        actorManifestSha256=expected_sha, actorMembers=len(members),
        custodyEntries=len(inventory), rootWrapperSha256=digest(source),
        command=command, startedUTC=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    ))
    with (outer / 'stdout').open('xb') as stdout, (outer / 'stderr').open('xb') as stderr:
        result = subprocess.run(command['outerArgv'], cwd=command['workingDirectory'],
                                stdout=stdout, stderr=stderr, check=False)
        for stream in (stdout, stderr):
            stream.flush()
            os.fsync(stream.fileno())
    document(outer / 'terminal.json', dict(
        exitCode=result.returncode,
        finishedUTC=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    ))
    outputs = {}
    actual = Path(command['outputDirectory'])
    if actual.exists():
        for path in sorted(actual.rglob('*')):
            if path.is_file():
                data = path.read_bytes()
                outputs[str(path.relative_to(actual))] = dict(bytes=len(data), sha256=digest(data))
    document(outer / 'saved-output-index.json', outputs)
    print(json.dumps(dict(exitCode=result.returncode, outputFiles=len(outputs), actual=str(actual))))
    raise SystemExit(result.returncode)


if __name__ == '__main__':
    main()
