"""Saved-byte evidence assembly only; never import targets or execute captures."""
from pathlib import Path
import gzip
import hashlib
import json
import os
import stat

BASE = Path(__file__).resolve().parent
DEST = BASE / 'overlay/docs/evidence/axon-codec-packaging-20261219'
GEN = DEST / '_generated'
OBJECTS = GEN / 'objects'
OBJECTS.mkdir(parents=True)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def put(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')

names = [
'oba-vpacc-codec-preservation-source-20261219',
'oba-vpacc-codec-preservation-independent-source-peer-20261219',
'oba-vpacc-codec-preservation-independent-saved-peer-20261219',
'oba-vpacc-codec-preimages-first-20261219',
'oba-codec-preservation-root-supervisor-20261219',
'oba-vpacc-codec-maintained-manufacture-source-20261219',
'oba-vpacc-codec-maintained-manufacture-bound-20261219',
'oba-vpacc-codec-maintained-manufacture-independent-source-peer-20261219',
'oba-vpacc-codec-maintained-manufacture-independent-saved-peer-20261219',
'oba-vpacc-codec-maintained-manufacture-first-20261219',
'oba-codec-manufacture-root-supervisor-20261219',
'oba-vpacc-codec-availability-source-20261219',
'oba-vpacc-codec-availability-independent-source-peer-20261219',
'oba-vpacc-codec-availability-independent-saved-peer-20261219',
'oba-vpacc-codec-availability-first-20261219',
'oba-codec-availability-root-supervisor-20261219',
'oba-axon-real-artifact-guard-source-20261219',
'oba-axon-real-artifact-guard-successor1-20261219',
'oba-axon-real-artifact-guard-successor1-source-20261219',
'oba-axon-real-artifact-guards-independent-source-peer-20261219',
'oba-axon-real-artifact-guards-independent-saved-peer-20261219',
'oba-axon-real-artifact-guards-first-20261219',
'oba-real-guard-root-supervisor-20261219',
'oba-axon-raw-subprocess-observer-source-20261219',
'oba-axon-raw-subprocess-observer-successor1-source-20261219',
'oba-axon-raw-subprocess-observer-successor2-source-20261219',
'oba-axon-raw-subprocess-observer-successor3-source-20261219',
'oba-axon-raw-subprocess-observer-independent-source-peer-20261219',
'oba-axon-raw-subprocess-observer-successor2-independent-source-peer-20261219',
'oba-axon-raw-subprocess-observer-successor3-independent-source-peer-20261219',
]
assert all((Path('/tmp') / n).is_dir() for n in names)
private = []
selected = []
excluded = []

# Ownership uses only the already reviewed public summary and receipt. Raw global
# container IDs/names, labels and mount listings remain external by reference.
extra = [
Path('/tmp/oba-axon-podman-ownership-summary-successor2-first-20261219/summary.json'),
Path('/tmp/oba-axon-podman-ownership-successor2-independent-saved-peer-20261219/receipt.json'),
Path('/tmp/oba-axon-ownership-root-supervisor-20261219/ROOT-GO.json'),
Path('/tmp/oba-axon-premanufacture-artifact-inventory-ae098-20261219/receipt.json'),
Path('/tmp/oba-axon-premanufacture-apar-witness-addendum-20261219/receipt.json'),
Path('/tmp/oba-axon-premanufacture-apar-witness-addendum-20261219/tracked-metadata-preimages.json'),
Path('/tmp/oba-axon-raw-subprocess-observer-successor3-peer-control-scope-20261219.json'),
]

def row(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode):
        return dict(source=str(path), kind='symlink' if path.is_symlink() else 'other',
                    mode=stat.S_IMODE(info.st_mode),
                    target=os.readlink(path) if path.is_symlink() else None)
    body = path.read_bytes()
    return dict(source=str(path), kind='file', mode=stat.S_IMODE(info.st_mode),
                sha256=sha(body), bytes=len(body))

for name in names:
    root = Path('/tmp') / name
    for path in sorted(root.rglob('*')):
        if path.is_dir() and not path.is_symlink():
            continue
        rel = path.relative_to(root)
        why = None
        if 'private' in rel.parts or 'environment-private' in path.name:
            private.append(row(path))
            continue
        if '__pycache__' in rel.parts or path.suffix in {'.pyc', '.pyo'}:
            why = 'Disposable compiled Python cache; hash reference only'
        if name == 'oba-axon-real-artifact-guards-first-20261219':
            if rel.parts[0] in {'pytest-tmp', 'outer-managed-captures'}:
                # Managed captures are genuine raw observations and are retained;
                # pytest's isolated package copies are represented by tree ledgers.
                if rel.parts[0] == 'pytest-tmp':
                    why = 'Isolated copied test packages; full tree ledger retained'
            if rel.parts[0] == 'retained-echo':
                if 'actual-echo-process' not in rel.parts and path.name not in {
                    'post-source-change-stderr.log','post-source-change-stdout.log'}:
                    why = 'Retained copied project; full tree ledger and echo records retained'
        if path.suffix in {'.pod', '.xetolib', '.so', '.dylib'}:
            why = 'New product/runtime binary; identity and member metadata retained'
        if why:
            item = row(path); item['reason'] = why; excluded.append(item)
        elif path.is_symlink():
            item = row(path); item['reason'] = 'Physical alias represented by metadata only'; excluded.append(item)
        else:
            selected.append(path)
selected.extend(extra)
selected = sorted(set(selected), key=str)
# Require the actual saved guard receipt: never infer it from actual status.
guard_receipt = Path('/tmp/oba-axon-real-artifact-guards-independent-saved-peer-20261219/receipt.json')
assert guard_receipt in selected and guard_receipt.is_file(), 'Saved guard receipt still pending'
source_rows = [row(p) for p in selected]
put(BASE / 'SOURCE-SELECTION.json', dict(files=source_rows, selection='Exact frozen closed-source membership before compression'))
os.chmod(BASE / 'SOURCE-SELECTION.json', 0o444)
logical = []
for path, actual in zip(selected, source_rows):
    data = path.read_bytes()
    assert sha(data) == actual['sha256']
    digest = actual['sha256']
    stored = OBJECTS / (digest + '.gz')
    if not stored.exists():
        with stored.open('wb') as output:
            with gzip.GzipFile(filename='', fileobj=output, mode='wb', mtime=0, compresslevel=9) as encoded:
                encoded.write(data)
        os.chmod(stored, 0o444)
    packed = stored.read_bytes()
    assert gzip.decompress(packed) == data
    logical.append(dict(actual, logical=str(path).removeprefix('/tmp/'),
                        stored=str(stored.relative_to(DEST)), storedSHA256=sha(packed),
                        storedBytes=len(packed), storedMode=292, encoding='gzip/mtime0/empty-name'))
put(GEN / 'COPY-INDEX.json', dict(logicalFiles=logical, uniqueObjects=len(list(OBJECTS.iterdir())),
    sourceSelectionSHA256=sha((BASE/'SOURCE-SELECTION.json').read_bytes()),
    scope='Saved raw/source/provenance bytes only; no target unpickling or replay'))
put(GEN / 'EXTERNAL-EXCLUSIONS.json', dict(privateFullEnvironmentFiles=private,
    otherExternalObjects=excluded, privateContentsParsedOrCopied=False,
    ownershipRawPolicy='Only accepted public summary and saved receipt copied. All unrelated global raw ownership observations remain external.',
    note='The eight preserved original preimages include the old Xeto object explicitly retained; no newly manufactured product binary payload is copied.'))
summary = dict(logicalFiles=len(logical), uniqueObjects=len(list(OBJECTS.iterdir())),
    storedBytes=sum(p.stat().st_size for p in OBJECTS.iterdir()),
    privateEnvironmentFilesExcluded=len(private), otherObjectsExternal=len(excluded))
put(BASE / 'ASSEMBLY-RESULT.json', summary)
print(json.dumps(summary))
