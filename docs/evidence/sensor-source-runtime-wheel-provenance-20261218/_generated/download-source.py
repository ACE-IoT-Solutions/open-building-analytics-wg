"""Exact four reviewed wheel acquisitions only. No install, extraction or execution."""

import hashlib
import json
from pathlib import Path
import time
from urllib.request import Request, urlopen


HERE = Path(__file__).parent


def pin(path):
    body = path.read_bytes()
    return {'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest()}


def main():
    plan = json.loads((HERE / 'before.json').read_bytes())
    assert pin(Path(__file__))['sha256'] == plan['sourceSha256']
    for name, expected in plan['officialResponsePins'].items():
        assert pin(Path(name)) == expected, name
    assert len(plan['candidates']) == 4
    assert sum(row['bytes'] for row in plan['candidates']) == 17142587
    results = []
    for row in plan['candidates']:
        assert row['url'].startswith('https://files.pythonhosted.org/packages/')
        assert row['url'].endswith('/' + row['filename'])
        out = HERE / row['name']
        out.mkdir()
        (out / 'request-before.json').write_text(json.dumps(row, indent=2) + '\n')
        temporary = out / (row['filename'] + '.first.part')
        count = 0
        digest = hashlib.sha256()
        try:
            with urlopen(Request(row['url'], headers={
                'User-Agent': 'oba-reviewed-exact-source-wheel-acquisition',
                'Accept-Encoding': 'identity',
            }), timeout=60) as response:
                metadata = {'status': response.status, 'url': response.geturl(),
                    'headers': dict(response.headers), 'openedUnix': time.time()}
                (out / 'response-before-body.json').write_text(json.dumps(metadata, indent=2) + '\n')
                assert response.status == 200 and response.geturl() == row['url']
                with temporary.open('xb') as output:
                    while block := response.read(1024 * 1024):
                        output.write(block)
                        digest.update(block)
                        count += len(block)
                        assert count <= row['bytes']
            actual = {'bytes': count, 'sha256': digest.hexdigest()}
            (out / 'actual-first.json').write_text(json.dumps(actual, indent=2) + '\n')
            assert actual == {key: row[key] for key in ('bytes', 'sha256')}
            destination = out / row['filename']
            assert not destination.exists()
            temporary.rename(destination)
            results.append({'name': row['name'], 'path': str(destination), **actual})
            (HERE / 'progress.json').write_text(json.dumps(results, indent=2) + '\n')
        finally:
            (out / 'transfer-observation.json').write_text(json.dumps({
                'bytesWritten': count, 'sha256OfBytesRead': digest.hexdigest(),
                'partialPresent': temporary.exists(), 'noInstallOrCodeExecution': True,
            }, indent=2) + '\n')
    for name, expected in plan['officialResponsePins'].items():
        assert pin(Path(name)) == expected, name
    (HERE / 'download-complete.json').write_text(json.dumps({
        'artifacts': results, 'bytes': sum(row['bytes'] for row in results),
        'allExactRegistrySha256': True, 'wheelCodeExecuted': False,
        'installed': False, 'sharedCachesOrLocksModified': False,
    }, indent=2) + '\n')
    print(json.dumps({'downloaded': len(results), 'bytes': 17142587, 'allHashes': 'PASS'}))


if __name__ == '__main__':
    main()
