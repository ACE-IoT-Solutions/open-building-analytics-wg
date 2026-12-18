"""Strict foreign SQL metadata acceptance; no Axon/container/evaluator calls."""

import json
import re
from pathlib import Path
import shutil

import pytest

from packages.axon.harness.apar_api import APARError, selected_card
from packages.axon.harness.apar_metadata import authority
from packages.axon.harness.apar_policy import PATH
from scripts import apar_sql_custody as sql

ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture
def repository(tmp_path):
    for src in sql.custody_paths(ROOT):
        out = tmp_path / src.relative_to(ROOT)
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, out)
    for relative in sql.CARDS:
        out = tmp_path / relative
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / sql.PLAN / "card-proposed" / relative, out)
    api = tmp_path / PATH
    api.parent.mkdir(parents=True, exist_ok=True)
    api.write_bytes((ROOT / PATH).read_bytes())
    return tmp_path


def test_exact_current_and_prior_metadata_are_admitted(repository):
    frozen = authority()["cards"]
    for n in range(1, 29):
        identity = f"apar.r{n:02}"
        relative = f"rules/apar/r{n:02}/card.yaml"
        p = repository / relative
        card = selected_card(repository, identity)
        assert card["implementations"]["sql"]["path"] == sql.query_path(n)
        assert card["implementations"]["sql"]["status"] == "implemented"
        reviewed = json.loads(sql.before_sql_bytes(repository, relative, p.read_bytes()))
        reviewed["implementations"]["axon"] = frozen[identity]["implementations"]["axon"]
        assert reviewed == frozen[identity]
        p.write_bytes((ROOT / sql.PLAN / "card-preimages" / relative).read_bytes())
        assert (
            selected_card(repository, identity)["implementations"]["sql"]["status"]
            == "not_implemented"
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("path", "packages/sql/apar/rules/r02.sql"),
        ("path", None),
        ("status", "verified"),
        ("status", "not_implemented"),
        ("notes", "foreign replacement"),
        ("reason", "unverified"),
        ("expressible", False),
        ("extra", "unreviewed"),
    ],
)
def test_changed_sql_target_is_refused(repository, field, value):
    p = repository / "rules/apar/r01/card.yaml"
    card = json.loads(p.read_bytes())
    card["implementations"]["sql"][field] = value
    p.write_text(json.dumps(card))
    with pytest.raises(APARError, match="Unreviewed SQL capability"):
        selected_card(repository, "apar.r01")


@pytest.mark.parametrize("kind", ["other-language", "parameter", "identity", "format"])
def test_no_other_current_image_change_is_peeled(repository, kind):
    p = repository / "rules/apar/r01/card.yaml"
    raw = p.read_bytes()
    card = json.loads(raw)
    if kind == "other-language":
        card["implementations"]["rust"]["notes"] = "changed"
    elif kind == "parameter":
        card["parameters"][0]["default"] = 98765
    elif kind == "identity":
        card["id"] = "apar.r02"
    if kind == "format":
        p.write_bytes(raw + b" ")
    else:
        p.write_text(json.dumps(card))
    with pytest.raises(APARError, match="Unreviewed SQL capability"):
        selected_card(repository, "apar.r01")


@pytest.mark.parametrize("identity", ["apar.r00", "apar.r29", "apar.r1", None, True])
def test_unknown_ids_refuse_before_paths(repository, identity):
    with pytest.raises(APARError, match="Unknown exact APAR selector"):
        selected_card(repository, identity)


def test_missing_or_forged_foreign_custody_refuses(repository):
    p = repository / sql.INDEX
    p.write_bytes(p.read_bytes() + b" ")
    with pytest.raises(APARError, match="Unreviewed SQL capability"):
        selected_card(repository, "apar.r01")


def test_native_sql_notes_match_independently_frozen_records():
    source = (ROOT / PATH).read_text()
    matches = re.findall(r'^obaAparForeignSQLNotes: \(\) => (".*")$', source, re.M)
    assert len(matches) == 1
    native_notes = json.loads(matches[0])
    for n in range(1, 29):
        card = json.loads(
            (ROOT / sql.PLAN / f"card-proposed/rules/apar/r{n:02}/card.yaml").read_bytes()
        )
        assert native_notes == card["implementations"]["sql"]["notes"]
