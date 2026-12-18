"""Metadata/transport source controls; no SQL, package build or evaluator calls."""

from copy import deepcopy
import hashlib
import io
import json
from pathlib import Path
import shutil
from types import SimpleNamespace
from typing import Any, cast

import pytest

from packages.sql.harness import apar, apar_artifact
from scripts import apar_sql_custody as custody
from scripts.apar_profiles import sql_capability_errors

ROOT = Path(__file__).resolve().parents[2]
METADATA_ERRORS: tuple[type[Exception], ...] = (OSError, ValueError)


@pytest.fixture
def fixture(tmp_path):
    for p in custody.custody_paths(ROOT):
        target = tmp_path / p.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, target)
    for relative, row in custody.inventory(ROOT).items():
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / custody.PLAN / "card-preimages" / relative, target)
        query = tmp_path / row["queryPath"]
        query.parent.mkdir(parents=True, exist_ok=True)
        query.write_text("-- metadata-only source presence marker\n")
    return tmp_path


def admit(root):
    for relative in custody.CARDS:
        (root / relative).write_bytes(
            (root / custody.PLAN / "card-proposed" / relative).read_bytes()
        )


def test_exact_all28_batch_and_inverse(fixture):
    assert apar.validate_batch(fixture) == "default"
    admit(fixture)
    assert apar.validate_batch(fixture) == "positive"
    for relative, row in custody.inventory(fixture).items():
        current = (fixture / relative).read_bytes()
        old = (fixture / custody.PLAN / "card-preimages" / relative).read_bytes()
        assert hashlib.sha256(current).hexdigest() == row["proposed"]
        assert custody.before_sql_bytes(fixture, relative, current) == old


@pytest.mark.parametrize("kind", ["science", "other-language", "lexeme", "sql-path", "notes"])
def test_forged_whole_card_cannot_peel(fixture, kind):
    admit(fixture)
    relative = "rules/apar/r01/card.yaml"
    raw = (fixture / relative).read_bytes()
    if kind == "lexeme":
        raw += b" "
    else:
        card = json.loads(raw)
        if kind == "science":
            card["parameters"][0]["default"] = 12345
        elif kind == "other-language":
            card["implementations"]["r"]["notes"] = "forged"
        elif kind == "sql-path":
            card["implementations"]["sql"]["path"] = "packages/sql/apar/rules/r02.sql"
        else:
            card["implementations"]["sql"]["notes"] = "forged"
        raw = json.dumps(card).encode()
    with pytest.raises(ValueError):
        custody.before_sql_bytes(fixture, relative, raw)
    (fixture / relative).write_bytes(raw)
    with pytest.raises(ValueError):
        apar.validate_batch(fixture)


def test_partial_batch_refuses(fixture):
    relative = "rules/apar/r01/card.yaml"
    (fixture / relative).write_bytes(
        (fixture / custody.PLAN / "card-proposed" / relative).read_bytes()
    )
    with pytest.raises(ValueError, match="all28"):
        apar.validate_batch(fixture)


@pytest.mark.parametrize("member", ["index", "before", "after"])
def test_missing_custody_member_refuses(fixture, member):
    path = {
        "index": custody.INDEX,
        "before": custody.PLAN / "card-preimages/rules/apar/r01/card.yaml",
        "after": custody.PLAN / "card-proposed/rules/apar/r01/card.yaml",
    }[member]
    (fixture / path).unlink()
    with pytest.raises(METADATA_ERRORS):
        apar.validate_batch(fixture)


def test_index_hash_forgery_refuses(fixture):
    path = fixture / custody.INDEX
    d = json.loads(path.read_bytes())
    d["cards"][0]["before"] = "0" * 64
    path.write_text(json.dumps(d))
    with pytest.raises(ValueError, match="index"):
        custody.inventory(fixture)


@pytest.mark.parametrize(
    "mutate",
    [
        lambda c: c.update(id="apar.r29"),
        lambda c: c.update(family="other"),
        lambda c: c["pipeline"]["apar"].update(ruleNumber=True),
        lambda c: c["pipeline"]["apar"].update(policyId="other"),
        lambda c: c["implementations"]["sql"].update(status=[]),
        lambda c: c["implementations"]["sql"].update(expressible=False),
        lambda c: c["implementations"]["sql"].update(reason="unsupported"),
    ],
)
def test_semantic_identity_and_policy_gate(fixture, mutate):
    c = json.loads((fixture / custody.PLAN / "card-proposed/rules/apar/r01/card.yaml").read_bytes())
    mutate(c)
    assert sql_capability_errors(c, fixture)


def test_foreign_pipeline_and_unavailable_path_refuse(fixture):
    c = json.loads((fixture / "rules/apar/r01/card.yaml").read_bytes())
    c["implementations"]["sql"]["path"] = custody.query_path(1)
    assert sql_capability_errors(c, fixture)
    c["pipeline"].pop("apar")
    assert sql_capability_errors(c, fixture)


def test_nim_and_mixed_batch_precede_installed_probe(fixture, monkeypatch):
    monkeypatch.setattr(
        apar_artifact, "inspect", lambda *_: pytest.fail("premature installed import")
    )
    with pytest.raises(ValueError, match="unavailable"):
        apar.Installed(fixture, "/unused", "postgres", "poison")
    r = "rules/apar/r01/card.yaml"
    (fixture / r).write_bytes((fixture / custody.PLAN / "card-proposed" / r).read_bytes())
    with pytest.raises(ValueError, match="all28"):
        apar.Installed(fixture, "/unused", "postgres", "poison")


def test_exact_raw_params_and_binding_tokens():
    raw = b'{"params":{"old":1},"params":{"x":-0,"y":5.0e-324,"z":1e9999},"aparBinding":{"k":"\\u0000"},"id":"x"}'
    got = apar.raw_case_members(raw)
    assert got["params"] == b'{"x":-0,"y":5.0e-324,"z":1e9999}'
    assert got["aparBinding"] == b'{"k":"\\u0000"}'
    for invalid in (b"{} trailing", b'{"x":1,}', b'{"x":NaN}'):
        with pytest.raises(ValueError):
            apar.raw_case_members(invalid)


def test_native_first_stdout_survives_decode_failure(tmp_path, monkeypatch):
    actor = cast(apar.Installed, object.__new__(apar.Installed))
    actor.python = "/unused"
    actor.profile = "oba-apar-postgres-v1"
    actor.dsn = None
    p = tmp_path / "case.json"
    p.write_bytes(b'{"aparBinding":{},"params":{"x":-0}}')

    def run(command, **_):
        assert command[command.index("--rule") + 1] == "apar.r01"
        assert Path(command[command.index("--params") + 1]).read_bytes() == b'{"x":-0}'
        assert command[command.index("--input") + 1] == str(tmp_path / "input.csv")
        return SimpleNamespace(returncode=0, stdout=b"{broken native JSON", stderr=b"first stderr")

    monkeypatch.setattr(apar.subprocess, "run", run)
    stream = io.StringIO()
    with pytest.raises(ValueError):
        actor.evaluate({"id": "apar.r01"}, {"id": "original"}, p, stream)
    saved = json.loads(stream.getvalue())
    assert saved["ruleId"] == "apar.r01" and saved["caseId"] == "original"
    assert bytes.fromhex(saved["stdoutHex"]) == b"{broken native JSON"
    assert bytes.fromhex(saved["stderrHex"]) == b"first stderr"


def test_three_field_compare_keeps_kinds_keys_order_bits():
    e: dict[str, Any] = dict(raw=[False, None], confirmed=[True, None], summary={"seconds": -0.0})
    a = dict(e, timeline={}, diagnostics=[])
    assert apar.compare(a, e) == []
    for bad in [
        dict(a, raw=[0, None]),
        dict(a, summary={"seconds": 0.0}),
        dict(a, confirmed=[None, True]),
        dict(a, summary={"seconds": -0.0, "extra": 1}),
    ]:
        assert apar.compare(bad, e)
    assert apar.compare({k: v for k, v in a.items() if k != "diagnostics"}, e)


def test_joint_r12_then_sql_schema_projection_is_exact():
    import gzip
    import jsonschema
    import referencing
    from scripts import apar_sql_schema as schema

    before = json.loads(gzip.decompress((ROOT / schema.EVIDENCE / "before.json.gz").read_bytes()))
    proposed = json.loads(
        gzip.decompress((ROOT / schema.EVIDENCE / "proposed.json.gz").read_bytes())
    )
    assert schema.proposed_schema(before) == proposed
    assert schema.before_apar_sql_schema(proposed) == before
    altered = deepcopy(proposed)
    altered["title"] = "unreviewed"
    assert schema.before_apar_sql_schema(altered) == altered
    resources = []
    for path in (ROOT / "spec").glob("*.schema.json"):
        document = json.loads(path.read_bytes())
        if "$id" not in document:
            continue
        resources.append((document["$id"], referencing.Resource.from_contents(document)))
    registry = referencing.Registry().with_resources(resources)
    validator = cast(Any, jsonschema.Draft202012Validator)(proposed, registry=registry)
    for relative in sorted(custody.CARDS):
        for lane in ("card-preimages", "card-proposed"):
            card = json.loads((ROOT / custody.PLAN / lane / relative).read_bytes())
            assert not list(validator.iter_errors(card)), relative
        card = json.loads((ROOT / custody.PLAN / "card-proposed" / relative).read_bytes())
        card["implementations"]["sql"]["path"] = custody.query_path(29)
        assert list(validator.iter_errors(card))
    card = json.loads((ROOT / custody.PLAN / "card-proposed/rules/apar/r01/card.yaml").read_bytes())
    card["id"] = "apar.r02"
    assert list(validator.iter_errors(card))
