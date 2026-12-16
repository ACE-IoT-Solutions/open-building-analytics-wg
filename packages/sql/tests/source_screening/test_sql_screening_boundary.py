"""Availability/card/engine refusals precede payload and database transport."""

import json
from pathlib import Path
import sys

import psycopg
import pytest

from packages.sql.source_screening import api, binding
from packages.sql.harness import run

ROOT = Path(__file__).resolve().parents[4]


class Poison:
    def __iter__(self):
        raise AssertionError("Payload was inspected")

    def __bool__(self):
        raise AssertionError("DSN was inspected")


def admitted(root, slug="ahu-ducthi"):
    card = json.loads((ROOT / "rules/openfdd" / slug / "card.yaml").read_bytes())
    card["implementations"]["sql"].update(
        status="implemented", path=binding.implementation_path(card["id"])
    )
    path = root / "rules/openfdd" / slug / "card.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(card))
    return path, card


def no_connect(*_, **__):
    raise AssertionError("Database must remain untouched")


@pytest.mark.parametrize("rule_id", binding.IDS)
def test_original_physical_nim_card_precedes_every_payload_and_dsn(tmp_path, monkeypatch, rule_id):
    from scripts.firstsix_sql_custody import PREIMAGES

    relative = Path("rules/openfdd") / rule_id[8:] / "card.yaml"
    target = tmp_path / relative
    target.parent.mkdir(parents=True)
    target.write_bytes((ROOT / PREIMAGES / relative).read_bytes())
    monkeypatch.setattr(psycopg, "connect", no_connect)
    with pytest.raises(binding.ScreeningSQLError, match="unavailable") as failure:
        api.evaluate(
            rule_id,
            Poison(),
            Poison(),
            Poison(),
            screening_binding=Poison(),
            dsn=Poison(),
            root=tmp_path,
        )
    assert failure.value.code == "not_implemented"


@pytest.mark.parametrize(
    "selected", [None, True, 1, [], "openfdd.fc1", "openfdd.AHU-DUCTHI", "openfdd.ahu-ducthi "]
)
def test_exact_identity_has_no_source15_or_canonical_fallback(monkeypatch, selected):
    monkeypatch.setattr(psycopg, "connect", no_connect)
    with pytest.raises(binding.ScreeningSQLError) as failure:
        api.evaluate(
            selected, Poison(), Poison(), Poison(), screening_binding=Poison(), dsn=Poison()
        )
    assert failure.value.code == "unknown_rule"


@pytest.mark.parametrize(
    "damage", ["path", "profile", "rule", "roles", "parameter_kind", "parameter_nan", "procedure"]
)
def test_bad_advertised_card_precedes_payload_and_dsn(tmp_path, monkeypatch, damage):
    path, card = admitted(tmp_path)
    if damage == "path":
        card["implementations"]["sql"]["path"] = "wrong.sql"
    elif damage == "profile":
        card["pipeline"]["sourceScreening"]["id"] = "openfdd-postgres-16b34032-v1"
    elif damage == "rule":
        card["pipeline"]["sourceScreening"]["sourceRuleId"] = "FC1"
    elif damage == "roles":
        card["roles"]["required"].pop()
    elif damage == "parameter_kind":
        card["parameters"][0]["default"] = True
    elif damage == "parameter_nan":
        card["parameters"][0]["default"] = float("nan")
    else:
        card["logic"]["steps"] = []
    path.write_text(json.dumps(card))
    monkeypatch.setattr(psycopg, "connect", no_connect)
    with pytest.raises(binding.ScreeningSQLError) as failure:
        api.evaluate(
            "openfdd.ahu-ducthi",
            Poison(),
            Poison(),
            Poison(),
            screening_binding=Poison(),
            root=tmp_path,
            dsn=Poison(),
        )
    assert failure.value.code == "invalid_card"


def test_admitted_duckdb_refuses_before_payload_or_dsn(tmp_path, monkeypatch):
    admitted(tmp_path)
    monkeypatch.setattr(psycopg, "connect", no_connect)
    with pytest.raises(binding.ScreeningSQLError) as failure:
        api.evaluate(
            "openfdd.ahu-ducthi",
            Poison(),
            Poison(),
            Poison(),
            screening_binding=Poison(),
            root=tmp_path,
            dsn=Poison(),
            engine="duckdb",
        )
    assert failure.value.code == "unsupported_engine"


@pytest.mark.parametrize("status", [True, [], {}, None, 1])
def test_malformed_capability_kinds_are_unavailable(tmp_path, monkeypatch, status):
    path, card = admitted(tmp_path)
    card["implementations"]["sql"]["status"] = status
    path.write_text(json.dumps(card))
    monkeypatch.setattr(psycopg, "connect", no_connect)
    with pytest.raises(binding.ScreeningSQLError) as failure:
        api.evaluate("openfdd.ahu-ducthi", Poison(), Poison(), root=tmp_path, dsn=Poison())
    assert failure.value.code == "not_implemented"


@pytest.mark.parametrize(
    "variant,engine,expected",
    [
        ("nim", "postgres", "not_implemented"),
        ("bad", "postgres", "invalid_card"),
        ("positive", "duckdb", "unsupported_engine"),
    ],
)
def test_harness_preflight_precedes_historical_pg_runtime_probe(
    tmp_path, monkeypatch, capsys, variant, engine, expected
):
    path, card = admitted(tmp_path)
    if variant == "nim":
        card["implementations"]["sql"].update(status="not_implemented", path=None)
    if variant == "bad":
        card["pipeline"]["sourceScreening"]["sourceRuleId"] = "FC1"
    path.write_text(json.dumps(card))
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(psycopg, "connect", no_connect)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "sql-harness",
            "--rules",
            "openfdd.ahu-ducthi",
            "--engine",
            engine,
            "--dsn",
            "must-not-connect",
            "--out",
            str(tmp_path / "never.json"),
        ],
    )
    assert run.main() == 2
    assert expected in capsys.readouterr().err
    assert not (tmp_path / "never.json").exists()
