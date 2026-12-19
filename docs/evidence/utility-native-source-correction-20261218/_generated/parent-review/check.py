import ast
import hashlib
import json
from pathlib import Path
import stat

base = Path('/tmp/oba-utility-si-python-native-source-20261218')
new = Path('/tmp/oba-utility-si-python-native-source-corrected1-20261218')
sha = lambda b: hashlib.sha256(b).hexdigest()
expected = {
    base: 'b11785a86d04a5c25755eb0464d31f6fc6a39f04026cec0458e00f012c4d1488',
    new: 'f0893e9c65085fc8c861760cd1c5085fb78bdd095ac742e50e3a109da528617b',
}
inventories = {}
for root, digest in expected.items():
    raw = (root / 'MANIFEST.json').read_bytes()
    assert sha(raw) == digest
    files = json.loads(raw)['files']
    for rel, row in files.items():
        path = root / rel
        assert path.is_file() and not path.is_symlink()
        data = path.read_bytes()
        assert len(data) == row['bytes'] and sha(data) == row['sha256'], rel
        assert stat.S_IMODE(path.stat().st_mode) == row['mode'], rel
    inventories[root] = files
oldfiles = inventories[base]
changed = [rel for rel in oldfiles if (base / rel).read_bytes() != (new / rel).read_bytes()]
assert changed == ['source/utility_native/util_monthly.py'], changed
prior = (base / changed[0]).read_text()
current = (new / changed[0]).read_text()
addition = '''        if isinstance(period, OpaquePeriod):
            return Obligation(
                "monthly-period-codec", "Bind opaque monthly period before group lookup"
            )
'''
assert current.count(addition) == 1
assert current.replace('from .model import OpaquePeriod\n', '', 1).replace(addition, '', 1).replace('values = groups.get(period, {}) if period is not None else {}', 'values = groups.get(period, {}) if isinstance(period, tuple) else {}', 1) == prior
assert current.index('if not utility:') < current.index('bas = history_energy')
assert current.index('if skip:') < current.index('period = bill.period') < current.index(addition) < current.index('values = groups.get')
controls_raw = (new / 'opaque-period-owner-hand-controls.json').read_bytes()
assert sha(controls_raw) == '649767a82ccf57ae034f02eb347e0328464393e92bfbdc9397737a3abb33cfe7'
controls = json.loads(controls_raw)['controls']
assert len(controls) == 7
assert [c['expected'] for c in controls[:2]] == ['monthly-period-codec obligation'] * 2
assert [c['expected']['value'] for c in controls[2:]] == [720.0, 0.0, 720.0, 0.0, None]
# Hand arithmetic, independent of all candidate modules.
assert abs(0 - 36000000) / 36000000 * 100 > 10
assert not abs(36000000 - 36000000) / 36000000 * 100 > 10
for path in (new / 'source').rglob('*.py'):
    ast.parse(path.read_text())
    assert len(path.read_text().splitlines()) < 500
receipt = dict(result='PASS_NARROW_SOURCE_CORRECTION_ONLY', manifests=[*expected.values()], originalMembers=len(oldfiles), unchangedOriginalMembers=len(oldfiles)-1, changed=changed, literalInverse=True, lookupChange='Non-null lookup after OpaquePeriod guard; established model union leaves Month tuple only', independentControls=7, original14Unchanged=True, noCandidateImportsOrCalls=True, publicAdmission=False, remainingOwners='Clock/scalar/period-codec/tie/reduction/nonfinite/priority/installed gates remain open')
Path('/tmp/oba-utility-native-successor1-parent-review-20261218/receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps(receipt, indent=2))
