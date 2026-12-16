"""Source authority and exact transport checks, independent of native detector output."""

import json
from pathlib import Path
import shutil

import pytest

from conformance.provenance import corpus_digest
from conformance.schedule_runtime import (
    authority_paths,
    compare,
    copy_context,
    decode_case,
    number,
)

ROOT = Path(__file__).resolve().parents[2]


def test_original_pg_and_hand_decode_all_525():
    kinds = {"success": 0, "refusal": 0}
    for slug in ("sched-1", "sched-247", "sched-motor-offhrs", "short-cycle"):
        for path in (ROOT / "rules/openfdd" / slug).glob("vectors/*/request.json"):
            case = decode_case(path, "openfdd." + slug, root=ROOT)
            assert case["request"] == path.read_text()
            kinds["refusal" if "error" in case["expected"] else "success"] += 1
    assert kinds == {"success": 395, "refusal": 130}


def test_kinds_keys_order_signed_zero_and_one_ulp():
    expected = {"a": [0.0, True, None, "1", 1.0]}
    for actual in (
        {"a": [-0.0, True, None, "1", 1.0]},
        {"a": [0, 1, None, "1", 1]},
        {"a": [0, True, None, 1, 1]},
        {"a": [0, True, None, "1", 1.0000000000000002]},
        {"a": [True, 0, None, "1", 1]},
        {"a": expected["a"], "extra": None},
    ):
        assert compare(actual, expected)
    assert not compare(expected, expected)
    assert number("0.10000000000000000000001", 1700) == 0.1
    assert compare(number("-0", 701), 0.0)


def test_missing_and_changed_source_context_rejected(tmp_path):
    with pytest.raises(FileNotFoundError):
        authority_paths(tmp_path)
    copy_context(ROOT, tmp_path)
    path = next(p for p in authority_paths(tmp_path) if p.suffix == ".gz")
    path.write_bytes(path.read_bytes() + b"changed")
    with pytest.raises(ValueError, match="checksum mismatch"):
        authority_paths(tmp_path)


@pytest.mark.parametrize(
    "language,relative",
    [
        ("python", "src/open_building_analytics/schedule_runtime/parameters/sched-1.json"),
        ("python", "src/open_building_analytics/schedule_runtime/protocol/message-policy-v2.json"),
        ("rust", "crates/oba-rules/src/schedule_runtime/data/sched-1.json"),
    ],
)
def test_runtime_json_invalidates_evidence(tmp_path, language, relative):
    copy_context(ROOT, tmp_path)
    package = tmp_path / "packages" / language
    path = package / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "packages" / language / relative, path)
    before = corpus_digest(tmp_path, language)
    value = json.loads(path.read_text())
    path.write_text(json.dumps(value) + "\n ")
    assert corpus_digest(tmp_path, language) != before
