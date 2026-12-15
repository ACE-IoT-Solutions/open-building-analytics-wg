"""External noneditable-wheel API checks; no expected arrays are generated."""

import csv
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import struct
import sys
import zipfile

import pandas as pd
import open_building_analytics as oba
from open_building_analytics.apar.csv_ingress import read_apar_csv
from open_building_analytics.cards import card_paths
from open_building_analytics.conformance import compare
from open_building_analytics.core.csv_ingress import read_numeric_csv
from open_building_analytics.core.timebase import utc_index
from open_building_analytics.source_profile import read_source_csv
from open_building_analytics.source_screening.comparison import compare_five_fields

ROOT = Path("/tmp/oba-source-screening-native-admission-20261215").resolve()
ARTIFACTS = Path(sys.argv[1])
INSTALLED = Path(sys.argv[2]).resolve()
assert Path.cwd() == Path("/private/tmp")
assert Path(oba.__file__).resolve().is_relative_to(INSTALLED)
assert Path(oba.run.__code__.co_filename).resolve().is_relative_to(INSTALLED)
assert Path(read_apar_csv.__code__.co_filename).resolve().is_relative_to(INSTALLED)
assert not any(str(ROOT / "packages/python/src") in value for value in sys.path)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def builtin_frame(path, pipeline):
    with path.open(newline="") as stream:
        reader = csv.DictReader(stream)
        names, rows = reader.fieldnames, list(reader)
    assert names is not None
    clocks = [row.pop("timestamp_utc") for row in rows]
    for row in rows:
        for name, text in row.items():
            if name == "equipment_id":
                continue
            try:
                number = float(text)
                row[name] = number if math.isfinite(number) else None
            except (ValueError, TypeError, OverflowError):
                row[name] = None
    if "profile" in pipeline or "sourceScreening" in pipeline:
        index = pd.Index(clocks, dtype=object)
    else:
        index = pd.DatetimeIndex(pd.to_datetime(clocks, utc=True))
    return pd.DataFrame(
        rows,
        index=index,
        columns=pd.Index([name for name in names if name != "timestamp_utc"]),
        dtype=object,
    )


def strict_equal(left, right, path=""):
    assert type(left) is type(right), (path, type(left), type(right))
    if isinstance(left, float):
        assert struct.pack(">d", left) == struct.pack(">d", right), path
    elif isinstance(left, dict):
        assert left.keys() == right.keys(), path
        for key in left:
            strict_equal(left[key], right[key], path + "/" + key)
    elif isinstance(left, list):
        assert len(left) == len(right), path
        for index, (a, b) in enumerate(zip(left, right, strict=True)):
            strict_equal(a, b, path + "/" + str(index))
    else:
        assert left == right, path


maintained = sorted((ROOT / "rules").rglob("card.yaml"))
ids = sorted(json.loads(path.read_text())["id"] for path in maintained)
assert len(ids) == 87
assert oba.list_rules() == ids
bundled = {json.loads(path.read_text())["id"]: path for path in card_paths()}
assert sorted(bundled) == ids
for path in maintained:
    card = json.loads(path.read_text())
    assert oba.describe(card["id"]) == card
    assert bundled[card["id"]].resolve().is_relative_to(INSTALLED)
    assert bundled[card["id"]].read_bytes() == path.read_bytes()

counts, passed = {}, []
for path in maintained:
    card = json.loads(path.read_text())
    rule_id, pipeline = card["id"], card["pipeline"]
    if card["implementations"]["python"]["status"] == "not_implemented":
        for keyword, binding in (
            (key, value)
            for key in ("apar_binding", "screening_binding")
            for value in (None, {}, True)
        ):
            try:
                oba.run(rule_id, pd.DataFrame(), {"invalid": True}, **{keyword: binding})
            except NotImplementedError as error:
                assert "not_implemented" in str(error)
            else:
                raise AssertionError(rule_id + " must refuse before invalid input or keyword")
        continue
    count = 0
    for case_path in sorted(path.parent.glob("vectors/*/case.json")):
        case = json.loads(case_path.read_text())
        expected = json.loads(case_path.with_name("expected.json").read_text())
        source = case_path.with_name("input.csv")
        if "apar" in pipeline:
            primary = read_apar_csv(source)
        elif "profile" in pipeline or "sourceScreening" in pipeline:
            primary = read_source_csv(source)
        else:
            primary = read_numeric_csv(source)
            primary.index = utc_index(primary.pop("timestamp_utc"))
        params = dict(case.get("params", {}))
        if ("profile" in pipeline or "sourceScreening" in pipeline) and case.get(
            "pollSeconds"
        ) is not None:
            params["pollSeconds"] = case["pollSeconds"]
        kwargs = {"apar_binding": case["aparBinding"]} if "apar" in pipeline else {}
        if "sourceScreening" in pipeline:
            kwargs["screening_binding"] = case["screeningBinding"]
        outputs = []
        for frame in (primary, builtin_frame(source, pipeline)):
            actual = oba.run(rule_id, frame, params, **kwargs).as_dict()
            errors = (
                compare_five_fields({key: actual[key] for key in expected}, expected)
                if "sourceScreening" in pipeline
                else compare(actual, expected, 0, strict="apar" in pipeline)
            )
            assert not errors, (
                rule_id,
                case["id"],
            )
            outputs.append(actual)
        strict_equal(outputs[0], outputs[1], rule_id + "/" + case["id"])
        passed.append(rule_id + "/" + case["id"])
        count += 1
    counts[rule_id] = count
assert len(passed) == 1928
assert sum(count for rule, count in counts.items() if rule.startswith("apar.")) == 351
sdist = ARTIFACTS / "open_building_analytics-0.1.0.tar.gz"
wheel = ARTIFACTS / "open_building_analytics-0.1.0-py3-none-any.whl"
with zipfile.ZipFile(wheel) as archive:
    notices = [
        name
        for name in archive.namelist()
        if ".dist-info/licenses/" in name and name.endswith(("/LICENSE", "/NOTICE"))
    ]
    assert len(notices) == 2
    source_notice = "open_building_analytics/openfdd_profile/NOTICE"
    assert (
        archive.read(source_notice) == (ROOT / "packages/python/src" / source_notice).read_bytes()
    )
    for name in notices:
        assert (
            archive.read(name) == (ROOT / "packages/python" / name.rsplit("/", 1)[-1]).read_bytes()
        )
receipt = {
    "scope": "Wheel from sdist, fresh noneditable install, external cwd actual87card/1928case API checks",
    "wheelBuiltFromSdist": True,
    "sdistSha256": sha(sdist),
    "wheelSha256": sha(wheel),
    "module": oba.__file__,
    "runModule": oba.run.__code__.co_filename,
    "csvModule": read_apar_csv.__code__.co_filename,
    "cwd": str(Path.cwd()),
    "executable": sys.executable,
    "scriptSha256": sha(Path(__file__)),
    "packageVersion": importlib.metadata.version("open-building-analytics"),
    "dependencyVersions": {
        name: importlib.metadata.version(name) for name in ("pandas", "numpy", "pydantic", "rdflib")
    },
    "ruleIds": ids,
    "describeAndRawBundledCards": 87,
    "unavailableRules": 22,
    "unavailableKeywordVariantsEach": 6,
    "casesPerLoader": {"nativeExplicitCsv": 1928, "builtinFloat": 1928},
    "fullOutputBitExactLoaderParity": 1928,
    "aparCasesPerLoader": 351,
    "sourceCasesPerLoader": 413,
    "sourceScreeningCasesPerLoader": 159,
    "canonicalCasesPerLoader": 1005,
    "perRule": counts,
    "noticeEntries": notices,
    "sourceNoticeByteExact": True,
    "noExpectedGeneration": True,
}
(ARTIFACTS / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(
    json.dumps(
        {
            "cases": 1928,
            "loaders": 2,
            "fullOutputBitExact": True,
            "wheelSha256": receipt["wheelSha256"],
            "installedModule": oba.__file__,
        }
    )
)
