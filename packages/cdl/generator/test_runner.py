"""Compiler CLI boundaries and immutable source metadata, without domain oracles."""

import json
import shutil
from pathlib import Path
import pytest
from packages.cdl.generator.run import bind, collect, main, supported_canonical_contract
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
        if supported_canonical_contract(read_json(path))
        and read_json(path)["implementations"]["cdl"].get("expressible") is not False
        for case in path.parent.glob("vectors/*/case.json")
    ]
    assert len(candidate) == len(expected) == 1005
    assert {case["ruleId"] for case in candidate} == {
        f"g36.mzvav.fc{number:02}" for number in range(1, 16)
    } | {"oba.sensor.flatline"}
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


@pytest.mark.parametrize("candidate", [False, True])
def test_metadata_only_apar_never_reaches_canonical_transport(tmp_path, monkeypatch, candidate):
    card = read_json(ROOT / "rules/apar/r01/card.yaml")
    monkeypatch.setattr(
        "packages.cdl.generator.run.catalog", lambda _: {card["id"]: (card, tmp_path)}
    )

    def forbidden(*_):
        raise AssertionError("Metadata-only APAR reached case/CSV transport")

    monkeypatch.setattr("packages.cdl.generator.run.case_sources", forbidden)
    assert collect(tmp_path, "*", candidate=candidate) == []


@pytest.mark.parametrize(
    "pipeline", [{"apar": {"policyId": "oba-apar-table-v1", "ruleNumber": 1}}, {"futureFamily": {}}]
)
def test_unknown_execution_contract_is_not_inferred_from_expressible_math(
    tmp_path, monkeypatch, pipeline
):
    card = read_json(ROOT / "rules/g36.mzvav/fc01/card.yaml")
    card["pipeline"] = pipeline
    card["implementations"]["cdl"]["status"] = "not_implemented"
    monkeypatch.setattr(
        "packages.cdl.generator.run.catalog", lambda _: {card["id"]: (card, tmp_path)}
    )
    assert collect(tmp_path, "*", candidate=True) == []
    card["implementations"]["cdl"]["status"] = "implemented"
    with pytest.raises(InputError, match="No approved CDL execution contract"):
        collect(tmp_path, "*", candidate=True)


@pytest.mark.parametrize("candidate", [False, True])
def test_claimed_apar_cannot_be_silently_skipped(tmp_path, monkeypatch, candidate):
    card = read_json(ROOT / "rules/apar/r01/card.yaml")
    card["implementations"]["cdl"].update(status="implemented", expressible=True)
    monkeypatch.setattr(
        "packages.cdl.generator.run.catalog", lambda _: {card["id"]: (card, tmp_path)}
    )
    with pytest.raises(InputError, match="No approved CDL execution contract"):
        collect(tmp_path, "*", candidate=candidate)


def test_apar_single_run_refuses_before_opening_input(tmp_path, capsys):
    out = tmp_path / "no-result.json"
    status = main(
        [
            "--root",
            str(ROOT),
            "run",
            "--rule",
            "apar.r01",
            "--input",
            str(tmp_path / "absent.csv"),
            "--out",
            str(out),
        ]
    )
    assert status == 2
    assert json.loads(capsys.readouterr().err)["error"]["code"] == "not_implemented"
    assert not out.exists()


def test_unknown_rule_id_with_canonical_shape_still_requires_an_execution_mapping(
    tmp_path, monkeypatch
):
    card = read_json(ROOT / "rules/g36.mzvav/fc01/card.yaml")
    card["id"] = "future.family.rule"
    card["implementations"]["cdl"]["status"] = "not_implemented"
    monkeypatch.setattr(
        "packages.cdl.generator.run.catalog", lambda _: {card["id"]: (card, tmp_path)}
    )
    assert collect(tmp_path, "*", candidate=True) == []
    card["implementations"]["cdl"]["status"] = "implemented"
    for candidate in (False, True):
        with pytest.raises(InputError, match="No approved CDL execution contract"):
            collect(tmp_path, "*", candidate=candidate)


@pytest.mark.parametrize("candidate", [False, True])
def test_apar_only_conformance_refuses_without_empty_success_report(
    tmp_path, monkeypatch, capsys, candidate
):
    def forbidden(*_):
        raise AssertionError("An unavailable selection reached Cargo execution")

    monkeypatch.setattr("packages.cdl.generator.run.execute", forbidden)
    output = tmp_path / "no-empty-success.json"
    output.write_text("stale")
    args = ["--root", str(ROOT), "conformance", "--rules", "apar.*", "--out", str(output)]
    if candidate:
        args.append("--candidate-generated")
    assert main(args) == 2
    assert json.loads(capsys.readouterr().err)["error"]["code"] == "not_implemented"
    assert not output.exists()
