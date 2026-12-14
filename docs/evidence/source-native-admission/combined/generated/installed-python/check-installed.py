"""Installed-wheel verification; fixtures are read-only independent evidence."""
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
from open_building_analytics.source_profile import read_source_csv

ROOT = Path('/tmp/oba-source-root-integration-20261214')
ARTIFACTS = Path('/tmp/oba-source-combined-python-package')
VENV = Path('/tmp/oba-source-combined-python-installed').resolve()
assert Path.cwd() == Path('/private/tmp')
assert Path(oba.__file__).resolve().is_relative_to(VENV)
assert Path(compare.__code__.co_filename).resolve().is_relative_to(VENV)
assert not any(str(ROOT / 'packages/python/src') in path for path in sys.path)
paths = sorted((ROOT/'rules').glob('*/*/card.yaml'))
ids = sorted(json.loads(p.read_text())['id'] for p in paths)
assert len(ids) == 31
assert oba.list_rules() == ids
assert len(card_paths()) == 31
for path in paths:
    card = json.loads(path.read_text())
    assert oba.describe(card['id']) == card
    installed = next(p for p in card_paths() if json.loads(p.read_bytes())['id'] == card['id'])
    assert installed.resolve().is_relative_to(VENV)
    assert installed.read_bytes() == path.read_bytes()


def round_trip(path, source):
    frame = pd.read_csv(path, float_precision='round_trip')
    clock = frame.pop('timestamp_utc')
    frame.index = pd.Index(clock.tolist(), dtype=object) if source else pd.DatetimeIndex(pd.to_datetime(clock, utc=True))
    return frame


def builtin_float(path, source):
    with path.open(newline='') as handle:
        reader = csv.DictReader(handle)
        names = [n for n in reader.fieldnames if n != 'timestamp_utc']
        rows = list(reader)
    def scalar(value):
        try: return float(value)
        except (TypeError, ValueError): return float('nan')
    frame = pd.DataFrame({name: [scalar(r[name]) for r in rows] for name in names}, dtype=float)
    clock = [row['timestamp_utc'] for row in rows]
    frame.index = pd.Index(clock, dtype=object) if source else pd.DatetimeIndex(pd.to_datetime(clock, utc=True))
    return frame

per_rule = {}
for card_path in paths:
    card = json.loads(card_path.read_text())
    source = 'profile' in card['pipeline']
    total = 0
    for path in sorted((card_path.parent/'vectors').glob('*/case.json')):
        case = json.loads(path.read_text())
        expected = json.loads((path.parent/'expected.json').read_text())
        params = dict(case.get('params', {}))
        if source and case.get('pollSeconds') is not None: params['pollSeconds'] = case['pollSeconds']
        outputs = []
        for loader in (round_trip, builtin_float):
            actual = oba.run(card['id'], loader(path.parent/'input.csv', source), params).as_dict()
            assert not compare(actual, expected, 0), (card['id'], case['id'], loader.__name__)
            outputs.append(actual)
        assert outputs[0] == outputs[1], (card['id'], case['id'], 'full output/timeline differs')
        if source:
            actual = oba.run(card['id'], read_source_csv(path.parent/'input.csv'), params).as_dict()
            assert actual == outputs[0], (card['id'], case['id'], 'Source CSV transport differs')
        total += 1
    per_rule[card['id']] = total
assert sum(per_rule.values()) == 1418
assert sum(v for k,v in per_rule.items() if k.startswith('openfdd.')) == 413
wheel = next(ARTIFACTS.glob('*.whl'))
sdist = next(ARTIFACTS.glob('*.tar.gz'))
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
with zipfile.ZipFile(wheel) as archive:
    notices = [n for n in archive.namelist() if n.endswith(('/LICENSE','/NOTICE'))]
    assert len(notices) == 3
    assert archive.read("open_building_analytics/openfdd_profile/NOTICE") == (ROOT/"packages/python/src/open_building_analytics/openfdd_profile/NOTICE").read_bytes()
    for filename in ('LICENSE','NOTICE'):
        entry = next(n for n in notices if ".dist-info/licenses/" in n and n.endswith('/'+filename))
        assert archive.read(entry) == (ROOT/'packages/python'/filename).read_bytes()
receipt = {'scope':'Fresh noneditable wheel built from sdist; external cwd; no output/oracle generation',
 'module':oba.__file__, 'compareModule':compare.__code__.co_filename, 'cwd':str(Path.cwd()),
 'executable':sys.executable,'pythonVersion':platform.python_version(),
 'wheelSha256':sha(wheel),'sdistSha256':sha(sdist),'scriptSha256':sha(Path(__file__)),
 'wheelBuiltFromSdist':True,'bundledCardsRawByteExact':31,'listAndDescribeExact':31,
 'casesPerLoader':{'pandasRoundTrip':1418,'builtinFloat':1418,'sourceCsv':413},
 'fullOutputAndTimelineParity':1418,'sourceProfileExactDecimalAndNullChecks':413,
 'perRule':per_rule,'notices':notices,
 'dependencies':{n:importlib.metadata.version(n) for n in ['pandas','numpy','pydantic','rdflib']}}
(ARTIFACTS/'installed-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
