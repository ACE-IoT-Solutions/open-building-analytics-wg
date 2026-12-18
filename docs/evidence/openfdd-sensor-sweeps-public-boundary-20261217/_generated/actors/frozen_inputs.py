"""Authenticate every frozen hand request AND expected before original imports/calls."""
import hashlib
import json
from pathlib import Path

MANIFEST_SHA256='0a1ea11e9f91c91b9dbde9a116dfe77e6edff46b0b7bce0215226dee85aa3bbf'
WIRE_ONLY_SQL=frozenset({
    'domain-hand-first/range-boolean-carrier',
    'domain-hand-carriers-first/nonnumeric-text-carrier',
})
NAMES=frozenset({'pandas-request.json','pandas-expected.json','sql-request.json','sql-expected.json'})


def authenticate(path):
    path=Path(path)
    raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==MANIFEST_SHA256,'Frozen hand manifest differs'
    manifest=json.loads(raw)
    assert manifest['pandasRequests']==manifest['sqlRequests']==44
    assert manifest['sqlWireOnlyGuards']==2 and len(manifest['files'])==176
    frozen={};pairs={};root=path.parent.resolve()
    for row in manifest['files']:
        relative=Path(row['path'])
        assert not relative.is_absolute() and '..' not in relative.parts
        assert relative.name in NAMES and row['path'] not in frozen
        file=root/relative
        assert file.resolve().is_relative_to(root)
        body=file.read_bytes()
        assert len(body)==row['bytes'] and hashlib.sha256(body).hexdigest()==row['sha256'],row['path']
        frozen[row['path']]=body
        pairs.setdefault(relative.parent.as_posix(),set()).add(relative.name)
    assert len(pairs)==44 and all(v==NAMES for v in pairs.values())
    sql_wire=set()
    for identity in pairs:
        expected=json.loads(frozen[identity+'/sql-expected.json'])
        if 'error'in expected:sql_wire.add(identity)
        assert 'error'not in json.loads(frozen[identity+'/pandas-expected.json'])
    assert sql_wire==WIRE_ONLY_SQL,'Unreviewed SQL wire-only identities'
    return manifest,frozen
