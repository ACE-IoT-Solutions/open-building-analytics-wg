"""Safe ZIP/RECORD byte comparison only; never extract, install or execute members."""

import base64
import configparser
import csv
import hashlib
from io import StringIO
import json
from pathlib import Path, PurePosixPath
import stat
import zipfile


HERE = Path(__file__).parent
INVENTORY = Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg/docs/evidence/sensor-python-source-runtime-prototype-20261218/_generated/runtime-distributions.json')
ORIGINAL_SITE = Path('/tmp/oba-econ-final-installed-python-20261215/venv/lib/python3.13/site-packages')


def pin(path):
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def read_record(raw):
    rows = list(csv.reader(StringIO(raw.decode('utf-8'))))
    assert all(len(row) == 3 for row in rows)
    assert len({row[0] for row in rows}) == len(rows)
    return {row[0]: {'hash': row[1], 'bytes': row[2]} for row in rows}


def record_hash(raw):
    return 'sha256=' + base64.urlsafe_b64encode(hashlib.sha256(raw).digest()).rstrip(b'=').decode()


def main():
    distributions = {row['name']: row for row in json.loads(INVENTORY.read_bytes()) if row['origin'] == 'Source'}
    before = json.loads((HERE / 'before.json').read_bytes())
    downloaded = json.loads((HERE / 'download-complete.json').read_bytes())
    assert len(downloaded['artifacts']) == 4
    reports = []
    for artifact in downloaded['artifacts']:
        path = Path(artifact['path'])
        assert pin(path) == {key: artifact[key] for key in ('bytes', 'sha256')}
        distribution = distributions[artifact['name']]
        site = Path(distribution['site'])
        info = distribution['distInfo']
        out = path.parent
        records_name = info + '/RECORD'
        byte_differences, mode_differences, membership_differences = [], [], {}
        membermap = {}
        with zipfile.ZipFile(path) as archive:
            entries = archive.infolist()
            assert len({entry.filename for entry in entries}) == len(entries)
            files = {}
            for entry in entries:
                name = entry.filename
                assert name == entry.orig_filename and '\0' not in name and '\\' not in name
                clean = name[:-1] if entry.is_dir() else name
                parts = PurePosixPath(clean).parts
                assert clean and not clean.startswith('/') and ':' not in parts[0]
                assert all(part not in {'', '.', '..'} for part in clean.split('/'))
                mode = entry.external_attr >> 16
                assert stat.S_IFMT(mode) in {0, stat.S_IFDIR if entry.is_dir() else stat.S_IFREG}
                if not entry.is_dir():
                    files[name] = entry
            for name in files:
                assert not any(str(parent) in files for parent in PurePosixPath(name).parents)
            assert len({name.casefold() for name in files}) == len(files)
            wheel_record_raw = archive.read(records_name)
            wheel_record = read_record(wheel_record_raw)
            installed_record_raw = (site / records_name).read_bytes()
            installed_record = read_record(installed_record_raw)
            assert set(wheel_record) == set(files)
            for name, entry in files.items():
                raw = archive.read(entry)  # ZIP CRC checked by zipfile; bytes are never executed.
                declared = wheel_record[name]
                if name == records_name:
                    assert declared == {'hash': '', 'bytes': ''}
                else:
                    assert declared == {'hash': record_hash(raw), 'bytes': str(len(raw))}, name
                qualified = site / name
                assert not qualified.is_symlink()
                if not qualified.is_file():
                    membership_differences.setdefault('wheelOnly', []).append(name)
                    continue
                expected = distribution['files'].get(name)
                assert expected is not None, name
                original = qualified.read_bytes()
                actual_pin = {'bytes': len(original), 'sha256': hashlib.sha256(original).hexdigest()}
                assert actual_pin == {key: expected[key] for key in ('bytes', 'sha256')}, name
                membermap[name] = {'bytes': len(raw), 'wheelSha256': hashlib.sha256(raw).hexdigest(),
                                  'qualifiedSha256': actual_pin['sha256']}
                if raw != original:
                    byte_differences.append({'path': name, 'wheel': membermap[name]['wheelSha256'],
                                             'qualified': actual_pin['sha256'],
                                             'class': 'INSTALLATION_SPECIFIC_RECORD' if name == records_name else 'UNEXPECTED'})
                zip_mode = stat.S_IMODE(entry.external_attr >> 16)
                actual_mode = stat.S_IMODE(qualified.stat().st_mode)
                if zip_mode != actual_mode:
                    mode_differences.append({'path': name, 'zipMode': zip_mode, 'qualifiedMode': actual_mode})
            installed_only = sorted(set(distribution['files']) - set(files))
            allowed_installed_only = {info + '/INSTALLER', info + '/REQUESTED'}
            unexpected_installed_only = sorted(set(installed_only) - allowed_installed_only)
            membership_differences['installedOnly'] = installed_only
            membership_differences['unexpectedInstalledOnly'] = unexpected_installed_only
            generated = {}
            for name in installed_only:
                original = (site / name).read_bytes()
                generated[name] = {'bytes': len(original), 'sha256': hashlib.sha256(original).hexdigest(),
                                   'contents': original.decode() if name in allowed_installed_only else None,
                                   'justification': 'INSTALLER identifies installation tool; REQUESTED identifies direct request'}
            (out / 'generated-install-metadata.json').write_text(json.dumps(generated, indent=2) + '\n')
            entrypoints = configparser.ConfigParser()
            entry_name = info + '/entry_points.txt'
            if entry_name in files:
                entrypoints.read_string(archive.read(entry_name).decode())
            console = dict(entrypoints['console_scripts']) if 'console_scripts' in entrypoints else {}
            outside_scripts = {}
            for name, row in installed_record.items():
                if name.startswith('../'):
                    command = PurePosixPath(name).name
                    assert command in console, name
                    original = ORIGINAL_SITE / name
                    raw = original.read_bytes()
                    assert row == {'hash': record_hash(raw), 'bytes': str(len(raw))}, name
                    outside_scripts[name] = {'originalPath': str(original.resolve()), **pin(original),
                        'entryPoint': console[command], 'firstLine': raw.splitlines()[0].decode(),
                        'justification': 'Installer-generated console entry point with installation-path shebang; not detector payload'}
            common_changes = {name: {'wheel': wheel_record[name], 'installed': installed_record[name]}
                              for name in set(wheel_record) & set(installed_record)
                              if wheel_record[name] != installed_record[name]}
            record_diff = {'wheelRaw': {'bytes': len(wheel_record_raw), 'sha256': hashlib.sha256(wheel_record_raw).hexdigest()},
                           'installedRaw': pin(site / records_name),
                           'wheelOnlyRows': sorted(set(wheel_record) - set(installed_record)),
                           'installedOnlyRows': {name: installed_record[name] for name in sorted(set(installed_record) - set(wheel_record))},
                           'changedCommonRows': common_changes,
                           'outsideScripts': outside_scripts}
            assert not common_changes
            assert not record_diff['wheelOnlyRows']
            assert set(record_diff['installedOnlyRows']) == set(installed_only) | set(outside_scripts)
            (out / 'record-differences.json').write_text(json.dumps(record_diff, indent=2) + '\n')
            (out / 'wheel-RECORD.csv').write_bytes(wheel_record_raw)
            (out / 'qualified-installed-RECORD.csv').write_bytes(installed_record_raw)
            (out / 'wheel-membermap.json').write_text(json.dumps(membermap, indent=2) + '\n')
        report = {'name': artifact['name'], 'wheel': artifact, 'safeUniqueFiles': len(files),
                  'zipMemberCountIncludingDirectories': len(entries),
                  'byteDifferences': byte_differences, 'modeDifferences': mode_differences,
                  'membershipDifferences': membership_differences,
                  'allWheelRecordRowsVerified': True, 'consoleScripts': len(outside_scripts),
                  'installedDistributionFiles': len(distribution['files']),
                  'numericRuntimeAndWheelMetadataByteExactExceptRecord': not any(row['class'] == 'UNEXPECTED' for row in byte_differences)
                      and not membership_differences.get('wheelOnly') and not unexpected_installed_only,
                  'installedOrExecuted': False}
        (out / 'projection-receipt.json').write_text(json.dumps(report, indent=2) + '\n')
        reports.append(report)
    for name, expected in before['officialResponsePins'].items():
        assert pin(Path(name)) == expected
    (HERE / 'projection-complete.json').write_text(json.dumps({'scope': 'ZIP_RECORD_ONLY_NO_INSTALL_EXECUTION',
        'artifacts': reports, 'script': pin(Path(__file__)),
        'unexpectedByteOrMembershipDifferences': sum(not row['numericRuntimeAndWheelMetadataByteExactExceptRecord'] for row in reports),
        'modeDifferences': sum(len(row['modeDifferences']) for row in reports)}, indent=2) + '\n')
    assert all(row['numericRuntimeAndWheelMetadataByteExactExceptRecord'] for row in reports)
    print(json.dumps({'artifacts': len(reports), 'wheelFiles': sum(row['safeUniqueFiles'] for row in reports),
                      'unexpectedByteDifferences': 0, 'modeDifferences': sum(len(row['modeDifferences']) for row in reports)}))


if __name__ == '__main__':
    main()
