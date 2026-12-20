"""Exact six-card SQL admission cannot change historical science or older scopes."""

from copy import deepcopy
import json
from pathlib import Path
import shutil

import pytest

from scripts.firstsix_sql_custody import CARD_PINS, PREIMAGES, preserves_card, render
from scripts.schedule_runtime_metadata import validate_custody
from scripts.unitary_profile_custody import preserves_global_card
from scripts.source_screening import validate_card
from scripts.r_screening_admission import before_card as before_r_screening_card

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("relative", CARD_PINS)
def test_exact_six_projection_is_separate_from_fourteen_unitary_profiles(relative):
    assert preserves_card(ROOT, relative, CARD_PINS[relative])
    assert not preserves_global_card(ROOT, relative, CARD_PINS[relative])
    current_body = (ROOT / relative).read_bytes()
    card = json.loads(before_r_screening_card(ROOT, relative, current_body))
    assert card["revision"] == 3 and card["status"] == "draft"
    assert not validate_card(json.loads(current_body), ROOT)
    assert (
        current_body
        == (
            ROOT / "packages/sql/source_screening/catalog" / (card["id"][8:] + ".json")
        ).read_bytes()
    )


@pytest.mark.parametrize(
    "mutation",
    [
        "roles",
        "parameters",
        "logic",
        "pipeline",
        "python",
        "rust",
        "sql_path",
        "sql_status",
        "sql_notes",
        "revision",
        "review_state",
        "preimage",
        "schema",
    ],
)
def test_projection_rejects_every_unreviewed_field(tmp_path, mutation):
    relative = next(iter(CARD_PINS))
    for rel in [relative, str(PREIMAGES / relative), "spec/rule-card.schema.json"]:
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, path)
    path = tmp_path / relative
    document = deepcopy(json.loads(path.read_bytes()))
    if mutation == "roles":
        document["roles"]["required"].pop()
    elif mutation == "parameters":
        document["parameters"][0]["max"] += 1
    elif mutation == "logic":
        document["logic"]["steps"].append("Foreign procedure")
    elif mutation == "pipeline":
        document["pipeline"]["sourceScreening"]["sourceRuleId"] = "FC1"
    elif mutation in {"python", "rust"}:
        document["implementations"][mutation]["status"] = "not_implemented"
    elif mutation.startswith("sql_"):
        document["implementations"]["sql"][mutation[4:]] = "foreign"
    elif mutation == "revision":
        document["revision"] += 1
    elif mutation == "review_state":
        document["status"] = "verified"
    else:
        target = tmp_path / (
            PREIMAGES / relative if mutation == "preimage" else Path("spec/rule-card.schema.json")
        )
        if mutation == "preimage":
            target.write_bytes(target.read_bytes() + b" ")
        else:
            schema = json.loads(target.read_bytes())
            schema["properties"]["revision"] = {"type": "string"}
            target.write_bytes(render(schema))
    path.write_bytes(render(document))
    if mutation == "schema":
        with pytest.raises(ValueError):
            preserves_card(tmp_path, relative, CARD_PINS[relative])
        return
    assert not preserves_card(tmp_path, relative, CARD_PINS[relative])


@pytest.mark.parametrize(
    "name",
    [
        "rules/openfdd/fc1/card.yaml",
        "rules/g36.szvav/fc02/card.yaml",
        "rules/openfdd/AHU-DUCTHI/card.yaml",
        "rules/openfdd/ahu-ducthi/card.yaml ",
    ],
)
def test_other_families_aliases_and_original_fifteen_never_project(name):
    assert not preserves_card(ROOT, name, "forged")


def test_original_schedule_protected_inventory_accepts_only_scoped_projection():
    assert not validate_custody(ROOT)


def test_schema_projection_preserves_exact_pre_profile_contract():
    from scripts.firstsix_sql_custody import before_sql, canonical_sha, SCHEMA_BEFORE
    from scripts.unitary_profile_custody import before_profiles, SCHEMA_BEFORE as PRE_PROFILE

    current = json.loads((ROOT / "spec/rule-card.schema.json").read_bytes())
    original = json.loads((ROOT / PREIMAGES / "spec/rule-card.schema.json").read_bytes())
    assert before_sql(current) == original
    assert before_sql(original) == original
    assert canonical_sha(before_sql(current)) == SCHEMA_BEFORE
    assert canonical_sha(before_profiles(before_sql(current))) == PRE_PROFILE


@pytest.mark.parametrize("mutation", ["sql_path", "pair", "old_python", "revision", "annotation"])
def test_schema_peel_never_erases_unreviewed_mutation(mutation):
    from scripts.firstsix_sql_custody import before_sql, canonical_sha, SCHEMA_BEFORE, SCHEMA_SQL
    from scripts.minimum_oa.custody import before_minimum_oa

    # Authenticate later whole-document overlays before targeting the SQL-only epoch.
    document = before_minimum_oa(json.loads((ROOT / "spec/rule-card.schema.json").read_bytes()))
    assert canonical_sha(document) == SCHEMA_SQL
    branch = document["allOf"][0]["else"]["allOf"][4]["then"]
    if mutation == "sql_path":
        branch["properties"]["implementations"]["properties"]["sql"]["oneOf"][1]["properties"][
            "path"
        ]["enum"].append("foreign.sql")
    elif mutation == "pair":
        branch["allOf"][0]["then"]["oneOf"][0]["properties"]["id"]["const"] = "openfdd.fc1"
    elif mutation == "old_python":
        branch["properties"]["implementations"]["properties"]["python"] = {}
    elif mutation == "revision":
        document["properties"]["revision"] = {"type": "string"}
    else:
        document["description"] = "Unreviewed schema metadata"
    assert before_sql(document) == document
    assert canonical_sha(before_sql(document)) != SCHEMA_BEFORE


@pytest.mark.parametrize(
    "engine,missing", [("postgres", False), ("duckdb", False), ("postgres", True)]
)
def test_only_complete_postgres_evidence_verifies_six_sql_cells(engine, missing):
    from conformance.build_matrix import build_matrix

    records = []
    for relative in CARD_PINS:
        card_path = ROOT / relative
        card = json.loads(card_path.read_bytes())
        records.extend(
            dict(
                ruleId=card["id"],
                caseId=json.loads(p.read_bytes())["id"],
                level=2,
                **{"pass": True},
                differences=[],
            )
            for p in card_path.parent.glob("vectors/*/case.json")
        )
    assert len(records) == 159
    affected = records[0]["ruleId"]
    if missing:
        records.pop(0)
    matrix = build_matrix(
        [
            dict(
                language="sql",
                engine=engine,
                results=records,
                _stale=False,
                _path="synthetic-negative-test.json",
            )
        ],
        ROOT,
    )
    for row in matrix["rules"]:
        if row["id"] not in {"openfdd." + Path(p).parent.name for p in CARD_PINS}:
            continue
        cell = row["languages"]["sql"]
        expected = (
            "failing" if engine != "postgres" or (missing and row["id"] == affected) else "verified"
        )
        assert cell["status"] == expected
        if expected == "verified":
            assert "DuckDB is unsupported" in cell["reason"]
