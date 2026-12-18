"""Exclusive fail-closed evidence and data custody, no formula implementation."""
import hashlib
import json
import os
import pickle
import stat
from pathlib import Path


def raw(path, data):
    with Path(path).open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def save(path, value):
    raw(path, (json.dumps(value, indent=2, ensure_ascii=True, allow_nan=False) + '\n').encode())


def opaque(path, value):
    try:
        captured = pickle.dumps(value, protocol=5)
    except Exception as error:
        save(Path(str(path) + '.observer-error.json'), {
            'phase': 'observer-opaque-serialization', 'scientificFailure': False,
            'class': type(error).__name__, 'message': str(error),
            'actualReturnedObjectAvailableInMemory': True, 'reexecutionPermitted': False})
        raise
    raw(path, captured)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_runtime(document):
    observed = []
    bad = []
    for row in document['files']:
        path = Path(row['path'])
        try:
            info = path.stat()
            value = {'path': str(path), 'bytes': info.st_size, 'sha256': digest(path),
                     'mode': stat.S_IMODE(info.st_mode),
                     'symlinkTarget': os.readlink(path) if path.is_symlink() else None}
            observed.append(value)
            if any(value[key] != row[key] for key in ('bytes', 'sha256', 'mode', 'symlinkTarget')):
                bad.append(str(path))
        except OSError as error:
            observed.append({'path': str(path), 'errorClass': type(error).__name__,
                             'message': str(error)})
            bad.append(str(path))
    inventories = {}
    for key, row in document['inventories'].items():
        base = Path(row['root'])
        current = sorted(str(p.relative_to(base)) for p in base.rglob('*') if p.is_file())
        inventories[key] = {'members': current, 'equal': current == sorted(row['members'])}
        if not inventories[key]['equal']:
            bad.append('inventory:' + key)
    return {'files': observed, 'inventories': inventories, 'mismatches': bad}


def check_packet(packet, manifest):
    actual = []
    expected = set()
    for row in manifest['files']:
        path = packet / row['relative']
        expected.add(row['relative'])
        value = {'relative': row['relative'], 'bytes': path.stat().st_size,
                 'sha256': digest(path), 'mode': stat.S_IMODE(path.lstat().st_mode),
                 'symlink': path.is_symlink()}
        actual.append(value)
    members = {str(p.relative_to(packet)) for p in packet.rglob('*') if p.is_file()}
    bad = [r['relative'] for r, e in zip(actual, manifest['files'])
           if r['bytes'] != e['bytes'] or r['sha256'] != e['sha256']
           or r['mode'] != e['mode'] or r['symlink']]
    if members != expected | {'MANIFEST.json'}:
        bad.append('closed-membership')
    return {'files': actual, 'mismatches': bad, 'members': sorted(members)}
