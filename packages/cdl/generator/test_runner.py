"""Compiler CLI boundaries and immutable source metadata, without domain oracles."""

import json
import shutil
from pathlib import Path
import pytest
from packages.cdl.generator.run import bind, collect, main
from packages.cdl.transport import InputError, read_json

ROOT = Path(__file__).resolve().parents[3]


def test_declared_absence_is_not_a_capability_claim(tmp_path):
    directory = tmp_path / "rules/fixture"
    directory.mkdir(parents=True)
    card = read_json(ROOT / "rules/g36.mzvav/fc01/card.yaml")
    card["implementations"]["cdl"]["status"] = "not_implemented"
    (directory / "card.yaml").write_text(json.dumps(card))
    shutil.copytree(ROOT / "rules/g36.mzvav/fc01/vectors/below-fan", directory / "vectors/one")
    assert collect(tmp_path, "*") == []
    candidate = collect(tmp_path, "*", candidate=True)
    assert len(candidate) == 1
    assert candidate[0]["generated"] and candidate[0]["card"]["pipeline"]


def test_candidate_bundle_contains_each_catalog_case():
    candidate = collect(ROOT, "*", candidate=True)
    expected = [
        case
        for path in (ROOT / "rules").rglob("card.yaml")
        if read_json(path)["implementations"]["cdl"].get("expressible") is not False
        for case in path.parent.glob("vectors/*/case.json")
    ]
    assert len(candidate) == len(expected)
    assert len({(c["ruleId"], c["caseId"]) for c in candidate}) == len(expected)


def test_unknown_selector_is_explicit():
    with pytest.raises(InputError) as error:
        collect(ROOT, "not-a-card", candidate=True)
    assert error.value.record["code"] == "not_implemented"


def test_huge_integer_parameter_and_unknown_override_are_stable():
    card = read_json(ROOT / "rules/g36.mzvav/fc02/card.yaml")
    for params, code in [
        ({"mixedAirError": 10**400}, "invalid_parameter"),
        ({"guess": 1}, "unknown_parameter"),
    ]:
        with pytest.raises(InputError) as error:
            bind(card, "invalid", [], params)
        assert error.value.record["code"] == code


def test_empty_commissioning_run_has_no_fabricated_timeline(tmp_path):
    card = read_json(ROOT / "rules/g36.mzvav/fc02/card.yaml")
    csv = tmp_path / "empty.csv"
    csv.write_text(
        ",".join(["timestamp_utc"] + [r["name"] for r in card["roles"]["required"]]) + "\n"
    )
    params = tmp_path / "params.json"
    params.write_text(json.dumps({"testModeStartedAt": 0}))
    out = tmp_path / "actual.json"
    status = main(
        [
            "--root",
            str(ROOT),
            "--artifacts",
            str(tmp_path / "artifacts"),
            "run",
            "--rule",
            card["id"],
            "--input",
            str(csv),
            "--params",
            str(params),
            "--out",
            str(out),
        ]
    )
    assert status == 0
    actual = json.loads(out.read_text())
    assert actual["raw"] == actual["confirmed"] == actual["timeline"] == []
    assert all(values == [] for values in actual["diagnostics"].values())
    assert actual["summary"] == {
        "status": "not_assessed",
        "reason": "no_data",
        "activeSeconds": 0,
        "coveredSeconds": 0,
        "faultSeconds": 0,
    }


def test_source_profile_single_run_refuses_before_opening_input(tmp_path, capsys):
    output = tmp_path / "report.json"
    status = main(
        [
            "--root",
            str(ROOT),
            "run",
            "--rule",
            "openfdd.fc1",
            "--input",
            str(tmp_path / "does-not-exist.csv"),
            "--out",
            str(output),
        ]
    )
    assert status == 2
    assert json.loads(capsys.readouterr().err)["error"]["code"] == "not_implemented"
    assert not output.exists()
