"""Independent safe ZIP and retained-payload review; no installation or package imports."""

import base64
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import zipfile

HERE = Path(__file__).parent
EPOCH = Path('/tmp/oba-sensor-source-runtime-wheel-acquisition-first-20261218')
INVENTORY = Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg/docs/evidence/sensor-python-source-runtime-prototype-20261218/_generated/runtime-distributions.json')
EXPECTED = {
    'numpy': (5508218, 'e0cf407a83118faf0463ade48a4533982f1737c7c58aac29e08855f7d9ad2977'),
    'pandas': (11193677, '7993f966066ad8d33e0011bc13937205e1a679fde3dae97a2f46c712dffce375'),
    'python-dateutil': (92853, 'a5e246f79eb80475e691bf93862cead98decd8a498cf53ba0516fcdc0f50dc1c'),
    'tzdata': (347839, '1a403fada01ff9221ca8044d701868fa132215d84beb92242d9acd2147f667a8'),
}


def digest(body):
    return hashlib.sha256(body).hexdigest()


def pin(path):
    body = path.read_bytes()
    return {'bytes': len(body), 'sha256': digest(body)}


def record(body):
    rows = list(csv.reader(io.StringIO(body.decode('utf-8'))))
    assert all(len(row) == 3 for row in rows)
    assert len({row[0] for row in rows}) == len(rows)
    return {row[0]: row[1:] for row in rows}


def main():
    distributions = {r['name']: r for r in json.loads(INVENTORY.read_bytes()) if r['origin'] == 'Source'}
    artifacts = json.loads((EPOCH / 'download-complete.json').read_bytes())['artifacts']
    assert set(distributions) == set(EXPECTED) == {a['name'] for a in artifacts}
    before = json.loads((EPOCH / 'before.json').read_bytes())
    for name, wanted in before['officialResponsePins'].items():
        assert pin(Path(name)) == wanted
    totals = {'zipFiles': 0, 'runtimeMembers': 0, 'metadataMembersExceptRecord': 0,
              'recordDifferences': 0, 'generatedMetadata': 0, 'modeDifferences': 0,
              'qualifiedFiles': 0}
    observations = []
    for artifact in artifacts:
        wanted_size, wanted_sha = EXPECTED[artifact['name']]
        assert pin(Path(artifact['path'])) == {'bytes': wanted_size, 'sha256': wanted_sha}
        dist = distributions[artifact['name']]
        site, info = Path(dist['site']), dist['distInfo']
        installed = set(dist['files'])
        for name, expected in dist['files'].items():
            retained = site / name
            assert not retained.is_symlink() and retained.is_file()
            assert pin(retained) == {k: expected[k] for k in ('bytes', 'sha256')}
            assert stat.S_IMODE(retained.stat().st_mode) == expected['mode']
            totals['qualifiedFiles'] += 1
        with zipfile.ZipFile(artifact['path']) as archive:
            all_entries = archive.infolist()
            assert len({e.filename for e in all_entries}) == len(all_entries)
            entries = {e.filename: e for e in all_entries if not e.is_dir()}
            assert len({name.casefold() for name in entries}) == len(entries)
            for name, entry in entries.items():
                assert name == entry.orig_filename and '\x00' not in name and '\\' not in name
                parts = PurePosixPath(name).parts
                assert not name.startswith('/') and ':' not in parts[0]
                assert all(p not in ('', '.', '..') for p in name.split('/'))
                assert stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG)
                assert not any(str(parent) in entries for parent in PurePosixPath(name).parents)
            record_name = info + '/RECORD'
            wheel_record = record(archive.read(record_name))
            retained_record = record((site / record_name).read_bytes())
            assert set(wheel_record) == set(entries)
            assert entries.keys() <= installed
            assert installed - entries.keys() == {info + '/INSTALLER', info + '/REQUESTED'}
            assert (site / info / 'INSTALLER').read_bytes() == b'uv'
            assert (site / info / 'REQUESTED').read_bytes() == b''
            totals['generatedMetadata'] += 2
            for name, entry in entries.items():
                body = archive.read(entry)
                if name == record_name:
                    assert wheel_record[name] == ['', '']
                    assert body != (site / name).read_bytes()
                    totals['recordDifferences'] += 1
                else:
                    encoded = base64.urlsafe_b64encode(hashlib.sha256(body).digest()).rstrip(b'=').decode()
                    assert wheel_record[name] == ['sha256=' + encoded, str(len(body))]
                    assert wheel_record[name] == retained_record[name]
                    assert body == (site / name).read_bytes()
                    if name.startswith(info + '/'):
                        totals['metadataMembersExceptRecord'] += 1
                    else:
                        totals['runtimeMembers'] += 1
                if stat.S_IMODE(entry.external_attr >> 16) != dist['files'][name]['mode']:
                    totals['modeDifferences'] += 1
                totals['zipFiles'] += 1
        observations.append({'name': artifact['name'], 'wheel': pin(Path(artifact['path'])),
                             'qualifiedFiles': len(installed)})
    assert totals == {'zipFiles': 3140, 'runtimeMembers': 3085,
                      'metadataMembersExceptRecord': 51, 'recordDifferences': 4,
                      'generatedMetadata': 8, 'modeDifferences': 74, 'qualifiedFiles': 3148}
    receipt = {'scope': 'Independent saved-artifact review; no extraction, install or execution',
               'totals': totals, 'artifacts': observations, 'reviewSource': pin(Path(__file__)),
               'inventory': pin(INVENTORY), 'unexpectedByteOrMembershipDifferences': 0,
               'wholeTreeModeEquality': False, 'currentPackageQualification': False}
    (HERE / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(totals))


if __name__ == '__main__':
    main()
