"""Seal closed C9 build/browser data; archive and logs remain outside selected inputs."""

import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile

source = Path('/tmp/oba-ocl-crosswalk-production-20261218')
destination = Path(__file__).parent
archive = destination / 'ocl-crosswalk-proof.tar.gz'
assert not archive.exists()
rows = []
for path in sorted(source.rglob('*')):
    assert not path.is_symlink(), path
    if not path.is_file():
        continue
    raw = path.read_bytes()
    rows.append({'path': 'proof/' + path.relative_to(source).as_posix(),
                 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
                 'mode': path.stat().st_mode & 0o777})
manifest = (json.dumps({'members': rows}, indent=2) + '\n').encode()
with tarfile.open(archive, 'w:gz', compresslevel=9) as tar:
    for row in rows:
        raw = (source / row['path'].removeprefix('proof/')).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == row['sha256']
        info = tarfile.TarInfo(row['path'])
        info.size, info.mode, info.mtime = len(raw), row['mode'], 0
        tar.addfile(info, io.BytesIO(raw))
    info = tarfile.TarInfo('MANIFEST.json')
    info.size, info.mode, info.mtime = len(manifest), 0o644, 0
    tar.addfile(info, io.BytesIO(manifest))
with tarfile.open(archive) as tar:
    members = tar.getmembers()
    assert len(members) == len(rows) + 1
    assert len({m.name for m in members}) == len(members)
    assert all(m.isfile() and not PurePosixPath(m.name).is_absolute()
               and '..' not in PurePosixPath(m.name).parts for m in members)
    assert tar.extractfile('MANIFEST.json').read() == manifest
    for row in rows:
        member = tar.getmember(row['path'])
        raw = tar.extractfile(member).read()
        assert member.size == row['bytes'] and member.mode == row['mode']
        assert hashlib.sha256(raw).hexdigest() == row['sha256']
receipt = {'archive': str(archive), 'archiveSha256': hashlib.sha256(archive.read_bytes()).hexdigest(),
           'archiveBytes': archive.stat().st_size, 'payloadMembers': len(rows),
           'payloadBytes': sum(row['bytes'] for row in rows),
           'manifestSha256': hashlib.sha256(manifest).hexdigest(),
           'allSafeUniqueRegularModesSizesHashesReread': True,
           'sourceEpochSealed': str(source)}
(destination / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt))
