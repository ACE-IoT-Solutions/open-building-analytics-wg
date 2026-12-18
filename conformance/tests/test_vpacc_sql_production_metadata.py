"""Source-only VPACC admission/custody/ordinary transport controls; no SQL/API calls."""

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

from packages.sql.harness import vpacc
from scripts import (
    vpacc_sql_custody as sql,
    vpacc_sql_schema as schema,
    vpacc_r_custody as r_custody,
)
from scripts.vpacc_profiles import validate_vpacc

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def repository(tmp_path):
    for p in sql.custody_paths(ROOT):
        out = tmp_path / p.relative_to(ROOT)
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, out)
    for p in r_custody.custody_paths(ROOT):
        out = tmp_path / p.relative_to(ROOT)
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, out)
    for name in sql.NAMES:
        relative = f"rules/vpacc/{name}/card.yaml"
        p = tmp_path / relative
        p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / sql.PLAN / "card-before" / relative, p)
        query = tmp_path / sql.query_path(name)
        query.parent.mkdir(parents=True, exist_ok=True)
        query.write_text("-- metadata marker only\n")
    p = tmp_path / "spec/vpacc/registry.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "spec/vpacc/registry.json", p)
    p = tmp_path / "spec/roles/oba-roles.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "spec/roles/oba-roles.json", p)
    return tmp_path


def promote(root):
    for relative in sql.CARDS:
        (root / relative).write_bytes((root / sql.PLAN / "card-proposed" / relative).read_bytes())


def test_exact_current_prior_inverse_and_r_chain(repository):
    assert vpacc.validate_batch(repository) == "default"
    promote(repository)
    assert vpacc.validate_batch(repository) == "positive"
    for relative, r in sql.inventory(repository).items():
        raw = (repository / relative).read_bytes()
        assert (
            sql.before_sql_bytes(repository, relative, raw)
            == (repository / sql.PLAN / "card-before" / relative).read_bytes()
        )
        old = r_custody.inventory(repository)[relative]
        assert r_custody.preserves_card(repository, relative, old["before"])


@pytest.mark.parametrize("kind", ["path", "status", "notes", "other-language", "science", "format"])
def test_unknown_card_mutation_refuses(repository, kind):
    promote(repository)
    p = repository / "rules/vpacc/airflow/card.yaml"
    raw = p.read_bytes()
    d = json.loads(raw)
    if kind == "path":
        d["implementations"]["sql"]["path"] = sql.query_path("zone-temperature")
    elif kind == "status":
        d["implementations"]["sql"]["status"] = "verified"
    elif kind == "notes":
        d["implementations"]["sql"]["notes"] = "unknown"
    elif kind == "other-language":
        d["implementations"]["r"]["notes"] = "unknown"
    elif kind == "science":
        d["parameters"][0]["default"] = 999
    if kind == "format":
        p.write_bytes(raw + b" ")
    else:
        p.write_text(json.dumps(d))
    with pytest.raises(ValueError):
        vpacc.validate_batch(repository)


def test_partial_and_missing_custody_refuse(repository):
    p = repository / "rules/vpacc/airflow/card.yaml"
    p.write_bytes(
        (repository / sql.PLAN / "card-proposed/rules/vpacc/airflow/card.yaml").read_bytes()
    )
    with pytest.raises(ValueError):
        vpacc.validate_batch(repository)
    (repository / sql.INDEX).unlink()
    with pytest.raises(OSError):
        vpacc.validate_batch(repository)


def test_schema_exact_scope_and_unknown_mutations(repository):
    before = json.loads(gzip.decompress((ROOT / schema.EVIDENCE / "before.json.gz").read_bytes()))
    after = json.loads(gzip.decompress((ROOT / schema.EVIDENCE / "proposed.json.gz").read_bytes()))
    assert (
        schema.proposed_schema(before) == after and schema.before_vpacc_sql_schema(after) == before
    )
    unknown = deepcopy(after)
    unknown["title"] = "unknown"
    assert schema.before_vpacc_sql_schema(unknown) == unknown
    with pytest.raises(ValueError):
        schema.proposed_schema(unknown)
    resources = []
    for p in (ROOT / "spec").glob("*.schema.json"):
        d = json.loads(p.read_bytes())
        if "$id" in d:
            resources.append((d["$id"], referencing.Resource.from_contents(d)))
    validator = cast(Any, jsonschema.Draft202012Validator)(
        after, registry=referencing.Registry().with_resources(resources)
    )
    for relative in sql.CARDS:
        for lane in ("card-before", "card-proposed"):
            card = json.loads((ROOT / sql.PLAN / lane / relative).read_bytes())
            assert not list(validator.iter_errors(card))
            card["implementations"]["sql"]["path"] = sql.query_path("unknown")
            assert list(validator.iter_errors(card))
    card = json.loads(
        (ROOT / sql.PLAN / "card-proposed/rules/vpacc/airflow/card.yaml").read_bytes()
    )
    card["id"] = "vpacc.zone-temperature"
    assert list(validator.iter_errors(card))


def test_approved_semantic_paths_and_foreign_reverse(repository):
    promote(repository)
    for relative in sql.CARDS:
        assert validate_vpacc(json.loads((repository / relative).read_bytes()), repository) == []
    card = json.loads((repository / "rules/vpacc/airflow/card.yaml").read_bytes())
    card["pipeline"] = {}
    assert validate_vpacc(card, repository)


def test_direct_original73_and_true_rich_signed_abi():
    rows = vpacc.validate_membership(ROOT)
    assert len(rows) == 73
    expected: dict[str, Any] = {
        "policyId": "p",
        "raw": [None, False],
        "confirmed": [None, True],
        "summary": {"seconds": -0.0},
        "diagnostics": {"x": []},
    }
    assert not vpacc.compare(deepcopy(expected), expected)
    for actual in [
        dict(expected, summary={"seconds": 0.0}),
        dict(expected, raw=[None, 0]),
        dict(expected, diagnostics={"x": None}),
        dict(expected, timeline={}),
    ]:
        assert vpacc.compare(actual, expected)


@pytest.mark.parametrize("kind", ["csv", "typed"])
def test_literal_original_transport_and_first_raw_retention(tmp_path, monkeypatch, kind):
    actor = cast(vpacc.Installed, object.__new__(vpacc.Installed))
    actor.python = "/unused"
    actor.profile = "oba-vpacc-postgres-v1"
    actor.dsn = None
    typed = (
        ',"typedInput":{"format":"vpacc-typed-rows-v1","path":"typed.json"}'
        if kind == "typed"
        else ""
    )
    case = tmp_path / "case.json"
    case.write_text(
        '{"id":"x","params":{"x":-0,"y":1e9999},"vpaccBinding":{"hardwareId":"a"}' + typed + "}"
    )
    (tmp_path / "input.csv").write_bytes(b"original,CSV\n")
    (tmp_path / "typed.json").write_bytes(
        b'{"timestamps":[],"equipment_ids":[],"columns":{"x":[false]}}'
    )

    def run(command, **_):
        if kind == "csv":
            assert (
                Path(command[command.index("--params") + 1]).read_bytes() == b'{"x":-0,"y":1e9999}'
            )
            assert Path(command[command.index("--csv") + 1]).read_bytes() == b"original,CSV\n"
        else:
            raw = Path(command[command.index("--json") + 1]).read_bytes()
            assert b'"x":-0,"y":1e9999' in raw and b'"x":[false]' in raw
        return SimpleNamespace(
            returncode=0, stdout=b"{first malformed result", stderr=b"first stderr"
        )

    monkeypatch.setattr(vpacc.subprocess, "run", run)
    stream = io.StringIO()
    d = json.loads(case.read_bytes())
    with pytest.raises(ValueError):
        actor.evaluate({"id": "vpacc.airflow"}, d, case, stream)
    row = json.loads(stream.getvalue())
    assert bytes.fromhex(row["stdoutHex"]) == b"{first malformed result"
    assert row["transport"]["kind"] == (
        "original-csv" if kind == "csv" else "original-declared-typed-via-public-json"
    )


def test_owned_error_cli_exit_is_not_process_failure(tmp_path, monkeypatch):
    actor = cast(vpacc.Installed, object.__new__(vpacc.Installed))
    actor.python = "/unused"
    actor.profile = "oba-vpacc-postgres-v1"
    actor.dsn = None
    case = tmp_path / "case.json"
    case.write_text('{"vpaccBinding":{}}')
    (tmp_path / "input.csv").write_text("original")
    body = {
        "policyId": "oba-vpacc-6964-corrected-60s-v1",
        "error": {"code": "invalid_timestamp", "path": "/frame/timestamps/0"},
    }
    monkeypatch.setattr(
        vpacc.subprocess,
        "run",
        lambda *_args, **_kwargs: SimpleNamespace(
            returncode=2, stdout=json.dumps(body).encode(), stderr=b""
        ),
    )
    assert actor.evaluate({"id": "vpacc.airflow"}, {"id": "x"}, case, io.StringIO()) == body


def test_original_case_input_hashes_are_not_replaced_by_identity_only(tmp_path):
    prefix = Path("docs/evidence/vpacc-sql-native-20261217/_generated/authority-before.json")
    ledger = Path("docs/evidence/vpacc-rich-hand-contracts/_generated/case-ledger.json")
    rows = json.loads((ROOT / ledger).read_bytes())
    paths = {prefix, ledger}
    for r in rows:
        paths.update(Path(r[k]) for k in ("sourceCase", "sourceInput", "richExpected"))
        d = json.loads((ROOT / r["sourceCase"]).read_bytes())
        if "typedInput" in d:
            paths.add(Path(r["sourceCase"]).parent / d["typedInput"]["path"])
    for p in paths:
        out = tmp_path / p
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / p, out)
    assert len(vpacc.validate_membership(tmp_path)) == 73
    p = tmp_path / rows[0]["sourceInput"]
    p.write_bytes(p.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="input bytes differ"):
        vpacc.validate_membership(tmp_path)
