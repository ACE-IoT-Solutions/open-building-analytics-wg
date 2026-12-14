"""Exercise only installed wheel code; canonical fixture files are read-only evidence."""
import csv
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import sys
import zipfile

import pandas as pd
import open_building_analytics as oba
from open_building_analytics.cards import card_paths
from open_building_analytics.conformance import compare

ROOT = Path('/tmp/oba-ascii-root-admission-20261214')
ARTIFACTS = Path('/tmp/oba-ascii-native-package')
VENV = Path('/tmp/oba-ascii-native-installed').resolve()
assert Path.cwd() == Path('/private/tmp')
assert Path(oba.__file__).resolve().is_relative_to(VENV)
assert Path(compare.__code__.co_filename).resolve().is_relative_to(VENV)
assert not any(str(ROOT / 'packages/python/src') in path for path in sys.path)
expected_ids = sorted(json.loads(p.read_text())['id'] for p in (ROOT/'rules').glob('*/*/card.yaml'))
assert len(expected_ids) == 16
assert oba.list_rules() == expected_ids
assert len(card_paths()) == 16
assert all(path.resolve().is_relative_to(VENV) for path in card_paths())
for path in (ROOT/'rules').glob('*/*/card.yaml'):
    card = json.loads(path.read_text())
    assert oba.describe(card['id']) == card
    installed = next(p for p in card_paths() if json.loads(p.read_bytes())['id'] == card['id'])
    assert installed.read_bytes() == path.read_bytes(), (card['id'], 'raw bundled bytes differ')


def round_trip(path):
    frame = pd.read_csv(path, float_precision='round_trip')
    frame.index = pd.DatetimeIndex(pd.to_datetime(frame.pop('timestamp_utc'), utc=True))
    return frame


def builtin_float(path):
    with path.open(newline='') as handle:
        reader = csv.DictReader(handle)
        names = [name for name in reader.fieldnames if name != 'timestamp_utc']
        rows = list(reader)
    def scalar(value):
        try:
            return float(value)
        except (TypeError, ValueError):
            return float('nan')
    frame = pd.DataFrame({name: [scalar(row[name]) for row in rows] for name in names}, dtype=float)
    frame.index = pd.DatetimeIndex(pd.to_datetime([row['timestamp_utc'] for row in rows], utc=True))
    return frame

passed = []
per_rule = {}
for card_path in sorted((ROOT/'rules').glob('*/*/card.yaml')):
    rule_id = json.loads(card_path.read_text())['id']
    count = 0
    for path in sorted((card_path.parent/'vectors').glob('*/case.json')):
        case = json.loads(path.read_text())
        expected = json.loads((path.parent/'expected.json').read_text())
        outputs = []
        for loader in (round_trip, builtin_float):
            actual = oba.run(rule_id, loader(path.parent/'input.csv'), case.get('params')).as_dict()
            errors = compare(actual, expected, 0)
            assert not errors, (rule_id, case['id'], loader.__name__, errors)
            outputs.append(actual)
        assert outputs[0] == outputs[1], (rule_id, case['id'], 'loader full-output mismatch')
        passed.append(rule_id+'/'+case['id'])
        count += 1
    per_rule[rule_id] = count
assert len(passed) == 1005

from open_building_analytics.core.csv_ingress import read_numeric_csv
assert Path(read_numeric_csv.__code__.co_filename).resolve().is_relative_to(VENV)
for fixture in sorted((ROOT/'classifiers/g36-mzvav/typed-inputs').glob('*/input.json')):
    case = json.loads(fixture.read_text())
    assert oba.classify_operating_state(case['binding'], case['inputs']) == json.loads((fixture.parent/'expected.json').read_text())
import tempfile
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder)/'mixed.csv'
    path.write_text('timestamp_utc,temperature\n1970-01-01T00:00:00Z,10\n1970-01-01T00:01:00Z,bad\n1970-01-01T00:02:00Z,12\n')
    frame = read_numeric_csv(path)
    assert frame.temperature.iloc[0] == 10 and pd.isna(frame.temperature.iloc[1]) and frame.temperature.iloc[2] == 12

wheel = ARTIFACTS/'open_building_analytics-0.1.0-py3-none-any.whl'
sdist = ARTIFACTS/'open_building_analytics-0.1.0.tar.gz'
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
with zipfile.ZipFile(wheel) as archive:
    notices = [name for name in archive.namelist() if name.endswith(('/LICENSE', '/NOTICE'))]
    assert len(notices) == 2
receipt = {
    'scope': 'Wheel built from sdist, fresh noneditable install, installed API from external cwd; no expected-output generation',
    'module': oba.__file__, 'compareModule': compare.__code__.co_filename,
    'cwd': str(Path.cwd()), 'executable': sys.executable,
    'pythonVersion': platform.python_version(), 'packageVersion': importlib.metadata.version('open-building-analytics'),
    'dependencies': {name: importlib.metadata.version(name) for name in ['pandas','numpy','pydantic','rdflib']},
    'sdist': str(sdist), 'sdistSha256': sha(sdist),
    'wheel': str(wheel), 'wheelSha256': sha(wheel), 'wheelBuiltFromSdist': True, 'installedTypedIngressFixtures': 5, 'installedMixedCsvNeighbors': True,
    'scriptSha256': sha(Path(__file__)), 'bundledRuleIds': expected_ids,
    'describeMatchesAllSourceCards': True, 'rawBundledCardBytesMatchCheckout': True, 'bundledCardFiles': len(card_paths()), 'noticeEntries': notices,
    'casesPassedPerLoader': {'pandasRoundTrip': len(passed), 'builtinFloat': len(passed)},
    'loaderFullOutputParityCases': len(passed), 'comparisonToleranceSeconds': 0,
    'casesPerRule': per_rule, 'cases': passed,
}
path = ARTIFACTS/'installed-receipt.json'
path.write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps({key:value for key,value in receipt.items() if key != 'cases'}, indent=2))
print('RECEIPT_SHA256', sha(path))

from open_building_analytics.core.csv_ingress import _cell, read_numeric_csv
assert _cell("1_000") is None and _cell("١.٢") is None
frame=read_numeric_csv(ROOT/"conformance/fixtures/ascii-decimal/input.csv")
values=[None if pd.isna(v) else v for v in frame.temperature]
assert values==[10,None,None,12]
assert _cell("1.0000000000000002").hex()==float("1.0000000000000002").hex()
print("Installed wheel ASCII rejection, mixed-neighbor preservation and exact f64 neighbors passed")
