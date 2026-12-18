"""Read-only local metadata plus exact official release JSON; never download wheels."""

import csv
import hashlib
from io import StringIO
import json
from pathlib import Path
import struct
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen


HERE = Path(__file__).parent
ROOT = Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg')
INVENTORY = ROOT / 'docs/evidence/sensor-python-source-runtime-prototype-20261218/_generated/runtime-distributions.json'
PROVIDER = Path('/tmp/oba-econ-final-installed-python-20261215/venv/lib/python3.13/site-packages')
VERSIONS = {'pandas': ('3.1.2', 'cp313-cp313-macosx_11_0_arm64'),
            'numpy': ('2.5.5', 'cp313-cp313-macosx_14_0_arm64'),
            'python-dateutil': ('4.0.0', 'py3-none-any'),
            'tzdata': ('2025.2', 'py2.py3-none-any')}


def pin(path):
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


class MessagePack:
    def __init__(self, raw):
        self.raw, self.at = raw, 0

    def take(self, size):
        result = self.raw[self.at:self.at + size]
        assert len(result) == size
        self.at += size
        return result

    def integer(self, size, signed=False):
        return int.from_bytes(self.take(size), 'big', signed=signed)

    def value(self):
        tag = self.integer(1)
        if tag <= 0x7f:
            return tag
        if tag >= 0xe0:
            return tag - 256
        if 0xa0 <= tag <= 0xbf:
            return self.take(tag & 31).decode()
        if 0x90 <= tag <= 0x9f:
            return [self.value() for _ in range(tag & 15)]
        if 0x80 <= tag <= 0x8f:
            return {self.value(): self.value() for _ in range(tag & 15)}
        if tag in {0xc0, 0xc2, 0xc3}:
            return {0xc0: None, 0xc2: False, 0xc3: True}[tag]
        if tag in {0xcc, 0xcd, 0xce, 0xcf, 0xd0, 0xd1, 0xd2, 0xd3}:
            return self.integer(1 << ((tag - (0xd0 if tag >= 0xd0 else 0xcc))), tag >= 0xd0)
        if tag in {0xd9, 0xda, 0xdb}:
            return self.take(self.integer(1 << (tag - 0xd9))).decode()
        if tag in {0xdc, 0xdd}:
            return [self.value() for _ in range(self.integer(2 << (tag - 0xdc)))]
        if tag in {0xde, 0xdf}:
            return {self.value(): self.value() for _ in range(self.integer(2 << (tag - 0xde)))}
        if tag in {0xc4, 0xc5, 0xc6}:
            return {'binaryHex': self.take(self.integer(1 << (tag - 0xc4))).hex()}
        if tag in {0xca, 0xcb}:
            return struct.unpack('>f' if tag == 0xca else '>d', self.take(4 if tag == 0xca else 8))[0]
        raise ValueError(f'Unhandled metadata MessagePack tag {tag:#x} at {self.at - 1}')


def safe(value):
    if isinstance(value, dict):
        return {str(key): safe(item) for key, item in value.items()}
    if isinstance(value, list):
        return [safe(item) for item in value]
    if isinstance(value, str) and value.startswith(('https://', 'http://')):
        url = urlsplit(value)
        if url.username or url.password or url.query or url.fragment:
            return {'urlWithoutCredentialsQueryFragment': urlunsplit((url.scheme, url.hostname or '', url.path, '', '')),
                    'originalUtf8Bytes': len(value.encode()), 'originalSha256': hashlib.sha256(value.encode()).hexdigest()}
    return value


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from strings(key)
            yield from strings(item)


def main():
    rows = [row for row in json.loads(INVENTORY.read_bytes()) if row['origin'] == 'Source']
    assert len(rows) == 4
    findings, local_before = [], {}
    for row in rows:
        name, version = row['name'], row['version']
        expected_version, tag = VERSIONS[name]
        assert version == expected_version
        out = HERE / name
        out.mkdir()
        info = Path(row['site']) / row['distInfo']
        local = {}
        for label, directory in [('qualifiedInstalled', info), ('originalProvider', PROVIDER / row['distInfo'])]:
            local[label] = {'path': str(directory), 'present': directory.is_dir(), 'files': {}}
            for filename in ['METADATA', 'WHEEL', 'RECORD', 'INSTALLER', 'REQUESTED', 'direct_url.json']:
                path = directory / filename
                if path.is_file():
                    local_before[str(path)] = pin(path)
                    item = {'pin': pin(path)}
                    if filename == 'direct_url.json':
                        item['parsedSanitized'] = safe(json.loads(path.read_bytes()))
                    elif filename in {'WHEEL', 'INSTALLER'}:
                        item['text'] = path.read_text()
                    local[label]['files'][filename] = item
        cache = []
        for generation in ['wheels-v6', 'wheels-v8']:
            entry = Path('/Users/acedrew/.cache/uv') / generation / 'pypi' / name / (version + '-' + tag)
            if entry.exists():
                details = {'locator': str(entry), 'resolved': str(entry.resolve()), 'expandedPayloadRehashed': False}
                for suffix in ['.http', '.msgpack']:
                    path = Path(str(entry) + suffix)
                    if path.is_file():
                        local_before[str(path)] = pin(path)
                        decoder = MessagePack(path.read_bytes())
                        parsed = decoder.value()
                        trailing = decoder.raw[decoder.at:]
                        details[suffix] = {'path': str(path), **pin(path), 'decodedSanitized': safe(parsed),
                            'decodedFirstObjectBytes': decoder.at,
                            'trailingFramingBytes': len(trailing),
                            'trailingFramingSha256': hashlib.sha256(trailing).hexdigest(),
                            'cacheFormatFullyInterpreted': False}
                cache.append(details)
        (out / 'local-origin-metadata.json').write_text(json.dumps({'installed': local, 'cache': cache}, indent=2) + '\n')
        url = f'https://pypi.org/pypi/{name}/{version}/json'
        request = {'url': url, 'method': 'GET', 'accept': 'application/json', 'requestedUnix': time.time(),
                   'wheelDownload': False, 'automaticRetries': 0}
        (out / 'registry-request-before.json').write_text(json.dumps(request, indent=2) + '\n')
        try:
            response = urlopen(Request(url, headers={'Accept': 'application/json',
                'User-Agent': 'oba-source-provenance-metadata-only'}), timeout=30)
        except HTTPError as error:
            response = error
        with response:
            status = response.status
            raw = response.read(5 * 1024 * 1024 + 1)
            assert len(raw) <= 5 * 1024 * 1024
            headers = {key: value for key, value in response.headers.items()
                       if key.lower() in {'content-type', 'date', 'etag', 'last-modified', 'cache-control', 'server'}}
        (out / 'registry-first.body').write_bytes(raw)
        (out / 'registry-first-response.json').write_text(json.dumps({'status': status, 'headers': headers,
            'body': pin(out / 'registry-first.body'), 'url': url}, indent=2) + '\n')
        candidates = []
        if status == 200:
            registry = json.loads(raw)
            assert registry['info']['version'] == version
            filename = name.replace('-', '_') + '-' + version + '-' + tag + '.whl'
            advertised = [item for item in registry['urls'] if item['filename'] == filename]
            assert len(advertised) <= 1
            for item in advertised:
                core = item.get('core-metadata', item.get('dist_info_metadata', False))
                core_hash = core.get('sha256') if isinstance(core, dict) else None
                hashes = [text for details in cache for field in ['.http', '.msgpack'] if field in details
                          for text in strings(details[field]['decodedSanitized']) if len(text) == 64]
                candidates.append({'filename': item['filename'], 'url': item['url'],
                    'sha256': item['digests']['sha256'], 'bytes': item['size'],
                    'requiresPython': item['requires_python'], 'yanked': item['yanked'],
                    'registryCoreMetadataSha256': core_hash,
                    'installedMetadataMatchesRegistryCoreDigest': core_hash == row['metadata']['sha256'] if core_hash else None,
                    'registryWheelDigestFoundInRetainedCacheMetadata': item['digests']['sha256'] in hashes,
                    'wheelBytesDownloadedOrAuthenticated': False})
        record = list(csv.reader(StringIO((info / 'RECORD').read_text())))
        classes = {'installationSpecific': [], 'wheelProvidedMetadata': [], 'runtimePayload': [], 'outsideSiteScripts': []}
        for filename, checksum, size in record:
            if filename.startswith('../'):
                category = 'outsideSiteScripts'
            elif filename.startswith(row['distInfo'] + '/'):
                member = filename.removeprefix(row['distInfo'] + '/')
                category = 'installationSpecific' if member in {'INSTALLER', 'REQUESTED', 'RECORD', 'direct_url.json'} else 'wheelProvidedMetadata'
            elif '__pycache__' in filename.split('/') or filename.endswith('.pyc'):
                category = 'installationSpecific'
            else:
                category = 'runtimePayload'
            classes[category].append({'path': filename, 'recordHash': checksum, 'recordBytes': size})
        (out / 'record-row-classes.json').write_text(json.dumps(classes, indent=2) + '\n')
        summary = {'name': name, 'version': version, 'wheelTag': tag, 'registryStatus': status,
                   'candidates': candidates, 'directUrlPresent': (info / 'direct_url.json').exists(),
                   'installer': (info / 'INSTALLER').read_text(),
                   'recordClassCounts': {key: len(items) for key, items in classes.items()}}
        (out / 'findings.json').write_text(json.dumps(summary, indent=2) + '\n')
        findings.append(summary)
    for filename, before in local_before.items():
        assert pin(Path(filename)) == before, filename
    receipt = {'scope': 'READ_ONLY_LOCAL_ORIGIN_AND_OFFICIAL_EXACT_REGISTRY_METADATA',
               'findings': findings, 'localMetadataPins': local_before,
               'localMetadataZeroDrift': True, 'downloadedCandidateWheels': 0,
               'installedOrImportedCandidateDistributions': 0, 'sharedCacheOrLockMutations': 0,
               'script': pin(Path(__file__))}
    (HERE / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(findings, indent=2))


if __name__ == '__main__':
    main()
