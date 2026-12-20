"""Exact AIRCx SQL admission proposals, hand membership and saved-first routing; no database."""

from copy import deepcopy
import gzip
import io
import json
from pathlib import Path
import shutil
from types import SimpleNamespace
from typing import Any, cast

import jsonschema
import pytest
import referencing

from packages.sql.harness import aircx
from scripts import aircx_sql_custody as sql, aircx_sql_schema as schema, aircx_r_custody as r
from scripts.aircx_metadata import validate_aircx
from scripts.joint_schema_custody import before_joint_schema

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def repository(tmp_path):
    for path in [*sql.custody_paths(ROOT), *r.custody_paths(ROOT)]:
        target = tmp_path / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    for relative in sql.CARDS:
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / sql.PLAN / "card-before" / relative, target)
    return tmp_path


def promote(root):
    for relative in sql.CARDS:
        (root / relative).write_bytes((root / sql.PLAN / "card-proposed" / relative).read_bytes())


def test_exact_seventeen_pairs_and_prior_r_custody(repository):
    assert aircx.validate_batch(repository) == "default"
    promote(repository)
    assert aircx.validate_batch(repository) == "positive"
    for relative, row in sql.inventory(repository).items():
        before, after = sql.pair(repository, row)
        assert sql.before_sql_bytes(repository, relative, after) == before
        assert sql.preserves_card(repository, relative, row["before"])
        assert not sql.preserves_card(repository, relative, "0" * 64)
        old = r.inventory(repository)[relative]
        assert r.preserves_card(repository, relative, old["beforeSha256"])
        original, admitted = r.pair(repository, old)
        assert r.historical_bytes(repository, repository / relative) == original
        (repository / relative).write_bytes(original)
        assert r.preserves_card(repository, relative, old["beforeSha256"])
        (repository / relative).write_bytes(admitted)
        assert r.preserves_card(repository, relative, old["beforeSha256"])
        (repository / relative).write_bytes(after)


@pytest.mark.parametrize("kind", ["path", "status", "notes", "other-language", "science", "format"])
def test_unknown_card_mutation_refuses(repository, kind):
    promote(repository)
    path = repository / sorted(sql.CARDS)[0]
    body = path.read_bytes()
    card = json.loads(body)
    if kind == "path":
        card["implementations"]["sql"]["path"] = sql.query_path(sql.NAMES[1])
    elif kind == "status":
        card["implementations"]["sql"]["status"] = "verified"
    elif kind == "notes":
        card["implementations"]["sql"]["notes"] = "unknown"
    elif kind == "other-language":
        card["implementations"]["r"]["notes"] = "unknown"
    elif kind == "science":
        card["parameters"][0]["default"] = 999
    path.write_bytes(body + b" " if kind == "format" else json.dumps(card).encode())
    with pytest.raises(ValueError):
        aircx.validate_batch(repository)
    assert not sql.preserves_card(repository, path.relative_to(repository).as_posix(), "0" * 64)


def test_partial_and_missing_member_refuse(repository):
    relative = sorted(sql.CARDS)[0]
    (repository / relative).write_bytes(
        (repository / sql.PLAN / "card-proposed" / relative).read_bytes()
    )
    with pytest.raises(ValueError):
        aircx.validate_batch(repository)
    (repository / sql.PLAN / "card-before" / relative).unlink()
    with pytest.raises(OSError):
        aircx.validate_batch(repository)


def validator(document):
    resources = []
    for path in (ROOT / "spec").glob("*.schema.json"):
        value = json.loads(path.read_bytes())
        if "$id" in value:
            resources.append((value["$id"], referencing.Resource.from_contents(value)))
    return cast(Any, jsonschema.Draft202012Validator)(
        document, registry=referencing.Registry().with_resources(resources)
    )


def test_schema_whole_inverse_and_exact_per_condition_paths():
    before = json.loads(gzip.decompress((ROOT / schema.EVIDENCE / "before.json.gz").read_bytes()))
    after = json.loads(gzip.decompress((ROOT / schema.EVIDENCE / "proposed.json.gz").read_bytes()))
    assert schema.proposed_schema(before) == after
    assert schema.before_aircx_sql_schema(after) == before
    assert before_joint_schema(after) == before_joint_schema(before)
    unknown = deepcopy(after)
    unknown["title"] = "unknown"
    assert schema.before_aircx_sql_schema(unknown) == unknown
    with pytest.raises(ValueError):
        schema.proposed_schema(unknown)
    check = validator(after)
    for relative in sql.CARDS:
        for lane in ("card-before", "card-proposed"):
            card = json.loads((ROOT / sql.PLAN / lane / relative).read_bytes())
            assert not list(check.iter_errors(card)), relative
        card = json.loads((ROOT / sql.PLAN / "card-proposed" / relative).read_bytes())
        card["implementations"]["sql"]["path"] = "packages/sql/aircx/bogus.sql"
        assert list(check.iter_errors(card))
        card["implementations"]["sql"]["path"] = sql.query_path(
            next(name for name in sql.NAMES if "aircx." + name != card["id"])
        )
        assert list(check.iter_errors(card))
    foreign = json.loads((ROOT / "rules/vpacc/airflow/card.yaml").read_bytes())
    foreign["implementations"]["sql"]["path"] = sql.query_path(sql.NAMES[0])
    assert list(check.iter_errors(foreign))


def test_proposed_cards_semantic_guard_without_canonical_changes(tmp_path):
    # Real original vectors/spec are read-only. Only each temporary card capability changes.
    for relative in sql.CARDS:
        path = tmp_path / relative
        shutil.copytree(ROOT / Path(relative).parent, path.parent, dirs_exist_ok=True)
        path.write_bytes((ROOT / sql.PLAN / "card-proposed" / relative).read_bytes())
        assert not validate_aircx(path, ROOT)
        card = json.loads(path.read_bytes())
        card = json.loads((ROOT / sql.PLAN / "card-proposed" / relative).read_bytes())
        card["implementations"]["sql"]["path"] = "packages/sql/aircx/bogus.sql"
        path.write_text(json.dumps(card))
        assert "C6 native path is not admitted for sql" in validate_aircx(path, ROOT)


def test_original454_membership_and_literal_recipe():
    assert len(aircx.validate_membership(ROOT)) == 454
    source = next(iter(json.loads((ROOT / aircx.CASES).read_bytes())["cases"]))
    request, expected = aircx.recipe(ROOT / source["path"])
    assert set(json.loads(request)) == {"frame", "aircx_binding", "parameters"}
    assert len(expected) == 10 and expected["conditionId"] == source["conditionId"]
    assert aircx.literal([aircx.Literal("-0.0"), aircx.Literal("1e-300")]) == "[-0.0,1e-300]"


def test_saved_first_malformed_cli_body(monkeypatch):
    item = json.loads((ROOT / aircx.CASES).read_bytes())["cases"][0]
    path = ROOT / item["path"]
    installed = cast(aircx.Installed, object.__new__(aircx.Installed))
    installed.python, installed.engine, installed.dsn = "/installed/python", "duckdb", None
    stream = io.StringIO()
    monkeypatch.setattr(
        aircx.subprocess,
        "run",
        lambda *a, **k: SimpleNamespace(returncode=0, stdout=b"not-json", stderr=b"first-stderr"),
    )
    with pytest.raises(ValueError):
        installed.evaluate({"id": item["conditionId"]}, {"id": item["caseId"]}, path, stream)
    saved = json.loads(stream.getvalue())
    assert saved["stdoutHex"] == b"not-json".hex() and saved["stderrHex"] == b"first-stderr".hex()
    assert saved["ruleId"] == item["conditionId"] and saved["caseId"] == item["caseId"]
    assert "--condition" in saved["argv"]


def test_declared_dependency_ranges_before_case_or_dsn():
    from packages.sql.harness.aircx_artifact import validate_dependencies

    evidence: dict[str, Any] = dict(
        pythonVersion=[3, 13, 14],
        runtimeDistributions={"duckdb": "2.0.1", "psycopg": "3.3.9", "psycopg-binary": "3.3.9"},
    )
    validate_dependencies(ROOT, evidence)
    for name, version in [
        ("duckdb", "1.4.0"),
        ("psycopg", "3.2.9"),
        ("psycopg", "4.0.0"),
        ("psycopg-binary", "3.3.1"),
    ]:
        wrong = deepcopy(evidence)
        wrong["runtimeDistributions"][name] = version
        with pytest.raises(ValueError):
            validate_dependencies(ROOT, wrong)
    evidence["pythonVersion"] = [3, 12, 9]
    with pytest.raises(ValueError):
        validate_dependencies(ROOT, evidence)


def test_existing_r12_historical_guard_and_complete_fixture_closure(tmp_path):
    from conformance.tests.schedule_runtime_admission_support import CARD_PINS, r12_paths
    from scripts.r12_card_custody import EVIDENCE, preserves_metadata

    paths = r12_paths(ROOT)
    from scripts.source_sql_custody import custody_paths as sql_paths

    own = {ROOT / EVIDENCE / "proposal.json"}
    rows = json.loads((ROOT / EVIDENCE / "proposal.json").read_bytes())["records"]
    own.update(
        ROOT / EVIDENCE / lane / row["path"] for row in rows for lane in ("before", "proposed")
    )
    assert len(own) == 45
    assert len(paths) == len(set(paths))
    assert set(paths) == own | set(sql_paths(ROOT))
    for path in paths:
        target = tmp_path / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    for slug, old_sha in CARD_PINS.items():
        relative = f"rules/openfdd/{slug}/card.yaml"
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / relative).read_bytes())
        assert preserves_metadata(tmp_path, relative, old_sha)
        target.write_bytes(target.read_bytes() + b" ")
        assert not preserves_metadata(tmp_path, relative, old_sha)
        target.write_bytes((ROOT / relative).read_bytes())
    relative = "rules/openfdd/sched-1/card.yaml"
    witness = tmp_path / EVIDENCE / "proposed" / relative
    witness.write_bytes(witness.read_bytes() + b" ")
    assert not preserves_metadata(tmp_path, relative, CARD_PINS["sched-1"])
    with pytest.raises(ValueError):
        r12_paths(tmp_path)


def test_ordinary_archive_authority_gate_requires_no_git(tmp_path, monkeypatch):
    from packages.sql.harness import aircx_artifact as artifact

    source = ROOT / sql.PLAN / "source-control-pins.json"
    target = tmp_path / sql.PLAN / source.name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(source.read_bytes())
    monkeypatch.setattr(artifact.subprocess, "run", lambda *a, **k: pytest.fail("Git/runtime call"))
    rows = artifact.authority_members(tmp_path)
    assert len(rows) == 682 and len({r["path"] for r in rows}) == 682
    assert sum(r["path"].startswith("packages/r/inst/aircx/") for r in rows) == 603
    target.write_bytes(target.read_bytes() + b" ")
    with pytest.raises(ValueError):
        artifact.authority_members(tmp_path)


@pytest.mark.parametrize("kind", ["missing", "changed", "duplicate", "subset", "source"])
def test_archive_authority_missing_or_forged_inventory_refuses(tmp_path, kind):
    from packages.sql.harness.aircx_artifact import authority_members

    source = ROOT / sql.PLAN / "source-control-pins.json"
    target = tmp_path / sql.PLAN / source.name
    target.parent.mkdir(parents=True, exist_ok=True)
    value = json.loads(source.read_bytes())
    if kind == "missing":
        with pytest.raises(OSError):
            authority_members(tmp_path)
        return
    if kind == "changed":
        value["members"][0]["sha256"] = "0" * 64
    elif kind == "duplicate":
        value["members"][1] = value["members"][0]
    elif kind == "subset":
        value["members"] = value["members"][:-1]
    else:
        value["source"] = "unknown"
    target.write_text(json.dumps(value))
    with pytest.raises(ValueError):
        authority_members(tmp_path)
