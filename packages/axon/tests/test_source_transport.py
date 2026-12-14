"""Source transport/identity checks contain no FDD math or generated expectations."""

import json
from typing import Any
import pytest
from packages.axon.harness.source_api import validated_pairs, selected_card
from packages.axon.harness.source_transport import (
    SourceError,
    csv_input,
    literal,
    parse_native,
)


def test_source_csv_equipment_labels_are_opaque(tmp_path):
    for labels in [("ahu-a", "ahu-b"), ("1", "01"), ("1", "2"), ("", "ahu-b")]:
        path = tmp_path / "input.csv"
        path.write_text(
            "timestamp_utc,equipment_id,supply_fan_command\n2026-01-01T00:00:00.000001Z,"
            + labels[0]
            + ",1\n2026-01-01T00:00:00.000002Z,"
            + labels[1]
            + ",1\n"
        )
        data = csv_input(path)
        assert data["columns"]["equipment_id"] == list(labels)
        assert data["timestamps"][0].endswith(".000001Z")
        assert data["columns"]["supply_fan_command"] == [1.0, 1.0]


@pytest.mark.parametrize(
    "body",
    [
        "timestamp_utc,p,p\n2026-01-01T00:00:00Z,1,2\n",
        "timestamp_utc,p\n2026-01-01T00:00:00Z\n",
        "timestamp_utc,p\n2026-01-01T00:00:00Z,1,2\n",
        'timestamp_utc,p\n2026-01-01T00:00:00Z,"unterminated\n',
    ],
)
def test_source_csv_bad_shapes_fail(tmp_path, body):
    path = tmp_path / "input.csv"
    path.write_text(body)
    with pytest.raises(SourceError):
        csv_input(path)


def test_native_result_identity_and_shape_refusals():
    good = [
        {"index": 0, "default": {}, "captured": {}},
        {"index": 1, "default": {}, "captured": {}},
    ]
    assert validated_pairs(good, 2) == [[{}, {}], [{}, {}]]
    for value in [
        None,
        {},
        [],
        good[:1],
        good + good[:1],
        [good[1], good[0]],
        [good[0], good[0]],
        [good[0], {"index": 1, "default": None, "captured": {}}],
        [good[0], {"index": True, "default": {}, "captured": {}}],
    ]:
        with pytest.raises(SourceError):
            validated_pairs(value, 2)


def test_literal_typed_huge_numbers_and_null_presence():
    assert literal({"x": None}) == '{"x":na()}'
    assert literal(True) == "true" and literal("2") == '"2"'
    assert literal(10**400) == "posInf()" and literal(-(10**400)) == "negInf()"
    assert literal(float("nan")) == "nan()"


def test_typed_native_error_envelope_is_preserved():
    envelope = {
        "code": "invalid_parameter",
        "path": '/params/bad|"key',
        "message": "Invalid explicit override",
    }
    with pytest.raises(SourceError) as caught:
        parse_native("ERROR: OBA_SOURCE_ERROR:" + json.dumps(envelope) + "\n")
    assert caught.value.envelope() == envelope


def test_native_json_numbers_are_not_canonical_string_decoded():
    assert parse_native(
        'OBA_BEGIN\n{"wire":[1,0.25,null],"ticks":["1767225600000001"]}\nOBA_END'
    ) == {"wire": [1, 0.25, None], "ticks": ["1767225600000001"]}


def test_source_capability_refusal_precedes_input_admission(tmp_path):
    path = tmp_path / "rules/openfdd/fc1/card.yaml"
    path.parent.mkdir(parents=True)
    card: dict[str, Any] = {
        "id": "openfdd.fc1",
        "implementations": {"axon": {"status": "not_implemented"}},
    }
    path.write_text(json.dumps(card))
    with pytest.raises(SourceError) as caught:
        selected_card(tmp_path, "openfdd.fc1")
    assert caught.value.code == "not_implemented"
    card["implementations"]["axon"]["status"] = "verified"
    path.write_text(json.dumps(card))
    assert selected_card(tmp_path, "openfdd.fc1")["id"] == "openfdd.fc1"


def test_altered_executing_source_cli_with_other_imports_is_refused(tmp_path):
    import os
    import subprocess
    import sys
    from packages.axon.harness.source_transport import ROOT, PACKAGE

    copied = tmp_path / "source_api.py"
    copied.write_bytes(
        (PACKAGE / "harness/source_api.py").read_bytes() + b"\n# altered executing driver\n"
    )
    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    result = subprocess.run(
        [
            sys.executable,
            str(copied),
            "--root",
            str(ROOT),
            "--rule",
            "openfdd.fc1",
            "--input",
            str(tmp_path / "missing.json"),
        ],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )
    assert (
        result.returncode == 2 and json.loads(result.stderr)["error"]["code"] == "invalid_runtime"
    )
    assert "Traceback" not in result.stderr


def test_source_batch_only_refusal_precedes_input_and_params(tmp_path):
    from packages.axon.harness.source_api import evaluate

    path = tmp_path / "rules/openfdd/fc1/card.yaml"
    path.parent.mkdir(parents=True)
    card: dict[str, Any] = {
        "id": "openfdd.fc1",
        "implementations": {"axon": {"status": "implemented"}},
    }
    path.write_text(json.dumps(card))
    with pytest.raises(SourceError) as caught:
        evaluate(tmp_path, "openfdd.fc1", {}, {"confirmationSeconds": "wrong"}, streaming=True)
    assert caught.value.code == "unsupported_streaming"
    card["implementations"]["axon"]["status"] = "not_implemented"
    path.write_text(json.dumps(card))
    with pytest.raises(SourceError) as caught:
        evaluate(tmp_path, "openfdd.fc1", {}, streaming=True)
    assert caught.value.code == "not_implemented"


def test_source_runtime_json_corruption_has_typed_cli_error(tmp_path, monkeypatch, capsys):
    import sys
    from packages.axon.harness import source_api, source_transport

    card_path = tmp_path / "rules/openfdd/fc1/card.yaml"
    card_path.parent.mkdir(parents=True)
    card_path.write_text(
        json.dumps({"id": "openfdd.fc1", "implementations": {"axon": {"status": "implemented"}}})
    )
    invalid = tmp_path / "runtime"
    invalid.mkdir()
    (invalid / "bindings.json").write_text("{}")
    monkeypatch.setattr(source_transport, "NATIVE", invalid)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "source-api",
            "--root",
            str(tmp_path),
            "--rule",
            "openfdd.fc1",
            "--input",
            str(tmp_path / "missing.json"),
        ],
    )
    assert source_api.main() == 2
    assert json.loads(capsys.readouterr().err)["error"]["code"] == "invalid_runtime"


@pytest.mark.parametrize("implementation", [None, {}, {"status": None}, {"status": []}])
def test_missing_or_malformed_source_capability_refuses_before_inputs(tmp_path, implementation):
    from packages.axon.harness.source_api import evaluate

    path = tmp_path / "rules/openfdd/fc1/card.yaml"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"id": "openfdd.fc1", "implementations": {"axon": implementation}}))
    with pytest.raises(SourceError) as caught:
        evaluate(tmp_path, "openfdd.fc1", {}, {"confirmationSeconds": True}, streaming=True)
    assert caught.value.code == "not_implemented"
