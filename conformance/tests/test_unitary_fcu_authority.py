"""Source authority custody and exact-value comparisons, without detector execution."""

import json
from pathlib import Path

import pytest

from conformance.unitary_fcu import (
    INVENTORY,
    authority_paths,
    cases,
    compare,
    copy_context,
)
from conformance.schedule_runtime import loads

ROOT = Path(__file__).resolve().parents[2]


def test_all_47_full_hand_envelopes_are_source_only():
    records = list(cases(ROOT))
    assert len(records) == 47
    assert len({r["id"] for r in records}) == 47
    assert {r["ruleId"] for r in records} == {f"g36.fcu.fc{i:02d}" for i in range(1, 6)}
    assert all("result" in r["expected"] and "trace" in r["expected"] for r in records)
    signed = next(r for r in records if r["id"].endswith("signed-zero-and-lexical-underflow"))
    assert "[-0,-0.0,-1e-400,-0.0]" in signed["request"]
    assert not compare(signed["expected"], signed["expected"])


def test_unknown_before_source_access(tmp_path):
    with pytest.raises(ValueError, match="Unknown canonical"):
        list(cases(tmp_path, "g36.fcu.fc99"))


@pytest.mark.parametrize("mutation", ["request", "expected", "inventory", "missing"])
def test_literal_and_inventory_tamper_refused(tmp_path, mutation):
    copy_context(ROOT, tmp_path)
    inventory = json.loads((tmp_path / INVENTORY).read_bytes())
    record = inventory["records"][0]
    path = tmp_path / (
        INVENTORY
        if mutation == "inventory"
        else record["expected" if mutation == "expected" else "request"]
    )
    if mutation == "missing":
        path.unlink()
        with pytest.raises(FileNotFoundError):
            authority_paths(tmp_path)
    else:
        path.write_bytes(path.read_bytes() + b" ")
        with pytest.raises(ValueError, match="checksum"):
            authority_paths(tmp_path)


def test_duplicate_json_identity_refused():
    with pytest.raises(ValueError, match="Duplicate authority key"):
        loads('{"ruleId":"g36.fcu.fc01","ruleId":"g36.fcu.fc02"}')


@pytest.mark.parametrize(
    "actual,expected",
    [(0.0, -0.0), (True, 1), (False, 0), (None, False), ([1], [1, 2]), ({"a": 1}, {"b": 1})],
)
def test_exact_comparison_rejects_kind_shape_and_zero_bits(actual, expected):
    assert compare(actual, expected)


def test_copy_context_is_complete_and_non_evaluating(tmp_path):
    copy_context(ROOT, tmp_path)
    assert list(cases(tmp_path)) == list(cases(ROOT))


@pytest.mark.parametrize(
    "language,relative",
    [
        ("python", "src/open_building_analytics/unitary_fcu/binding.json"),
        ("python", "src/open_building_analytics/unitary_fcu/errors.json"),
        ("python", "src/open_building_analytics/unitary_fcu/_generated/definitions.json"),
        ("rust", "crates/oba-rules/src/unitary_fcu/binding.json"),
    ],
)
def test_runtime_json_invalidates_only_selected_target(tmp_path, language, relative):
    from conformance.provenance import corpus_digest

    path = tmp_path / "packages" / language / relative
    path.parent.mkdir(parents=True)
    path.write_text('{"binding":1}')
    before = {name: corpus_digest(tmp_path, name) for name in ("python", "rust", "sql")}
    path.write_text('{"binding":2}')
    after = {name: corpus_digest(tmp_path, name) for name in before}
    assert after[language] != before[language]
    assert all(after[name] == before[name] for name in before if name != language)


def test_additive_membership_keeps_47_exact_native_cases():
    from conformance.unitary_fcu import IDS, native_cases

    records = [case for rule in IDS for case in native_cases(ROOT, rule)]
    assert len(records) == 47
    assert all(case["id"].startswith("native:") for case in records)


@pytest.mark.parametrize("mutation", ["missing", "identity", "duplicate", "request"])
def test_additive_membership_tamper(tmp_path: Path, mutation):
    import shutil
    from conformance.unitary_fcu import native_cases

    copy_context(ROOT, tmp_path)
    target = tmp_path / "rules/g36.fcu/fc01/native-vectors"
    shutil.copytree(ROOT / "rules/g36.fcu/fc01/native-vectors", target)
    folder = next(target.iterdir())
    if mutation == "missing":
        shutil.rmtree(folder)
    elif mutation == "duplicate":
        shutil.copytree(folder, target / "duplicate")
    elif mutation == "request":
        path = folder / "request.json"
        path.write_bytes(path.read_bytes() + b" ")
    else:
        path = folder / "authority.json"
        data = json.loads(path.read_bytes())
        data["diagnosticProfile"] = "legacy"
        path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        list(native_cases(tmp_path, "g36.fcu.fc01"))


@pytest.mark.parametrize("name", ["request.json", "expected.json", "authority.json"])
def test_native_literal_copies_are_explicit_corpus_inputs(tmp_path: Path, name):
    from conformance.provenance import corpus_digest

    folder = tmp_path / "rules/g36.fcu/fc01"
    folder.mkdir(parents=True)
    (folder / "card.yaml").write_text("{}")
    literal = folder / "native-vectors/hand" / name
    literal.parent.mkdir(parents=True)
    literal.write_text("{}")
    before = corpus_digest(tmp_path)
    literal.write_text("{ } ")
    assert corpus_digest(tmp_path) != before
