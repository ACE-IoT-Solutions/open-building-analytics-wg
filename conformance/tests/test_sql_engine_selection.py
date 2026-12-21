"""Incremental qualification must select the same engine contracts as the matrix."""

from copy import deepcopy
import json
from pathlib import Path
import sys

import pytest

from conformance.incremental import run_global
from conformance.sql_engines import required_engines, supported
from conformance.tests import test_contract
from packages.sql.harness.source_screening import ScreeningSQLError

ROOT = Path(__file__).resolve().parents[2]
corpus = test_contract.corpus


def actual_card(identifier):
    family, slug = identifier.rsplit(".", 1)
    return json.loads((ROOT / "rules" / family / slug / "card.yaml").read_text())


@pytest.mark.parametrize(
    "identifier",
    [
        "openfdd.fc1",
        "openfdd.fc15",
        "openfdd.cmd-1",
        "openfdd.ahu-ducthi",
        "openfdd.ahu-satdev",
        "openfdd.ahu-simul",
        "openfdd.dmp-1",
        "openfdd.vlv-1",
    ],
)
def test_postgres_only_contracts_do_not_become_duckdb_assessments(identifier):
    card = actual_card(identifier)
    assert required_engines(card) == {"postgres"}
    assert supported(card, "postgres") is True
    assert supported(card, "duckdb") is False


@pytest.mark.parametrize("identifier", ["g36.mzvav.fc01", "apar.r01", "vpacc.airflow"])
def test_portable_contracts_still_require_both_engines(identifier):
    assert required_engines(actual_card(identifier)) == {"duckdb", "postgres"}


def test_full_catalogue_keeps_all_postgres_rules_and_only_portable_duckdb_rules():
    cards = [json.loads(p.read_text()) for p in (ROOT / "rules").rglob("card.yaml")]
    cards = [c for c in cards if c["implementations"]["sql"]["status"] != "not_implemented"]
    assert len(cards) == 97
    assert sum(supported(c, "postgres") for c in cards) == 97
    assert sum(supported(c, "duckdb") for c in cards) == 76


def test_malformed_postgres_only_claim_is_not_silently_excluded():
    card = deepcopy(actual_card("openfdd.cmd-1"))
    card["pipeline"]["sourceScreening"]["sourceRuleId"] = "UNKNOWN"
    with pytest.raises(ScreeningSQLError):
        supported(card, "duckdb")


def test_incremental_per_rule_driver_does_not_request_postgres_only_on_duckdb(corpus):
    """The fixture refuses the offending request exactly as the real CLI does."""
    path = corpus / "rules/openfdd/cmd-1/card.yaml"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(actual_card("openfdd.cmd-1")))
    implementation = corpus / "packages/sql/rules.sql"
    implementation.parent.mkdir(parents=True)
    implementation.write_text("-- protocol fixture; no numerical qualification\n")
    for slug in ("first", "second"):
        card_path = corpus / f"rules/oba/{slug}/card.yaml"
        card = json.loads(card_path.read_text())
        card["implementations"]["sql"].update(path="packages/sql/rules.sql", status="implemented")
        card_path.write_text(json.dumps(card))
    fixture = test_contract.report(corpus)
    fixture.update(language="sql", engine="duckdb")
    driver = corpus / "driver.py"
    driver.write_text(
        "import json,pathlib,sys\n"
        "rule,out=sys.argv[1:]\n"
        "if rule=='openfdd.cmd-1': raise SystemExit('unsupported_engine')\n"
        f"report=json.loads({json.dumps(fixture)!r})\n"
        "report['results']=[r for r in report['results'] if r['ruleId']==rule]\n"
        "with pathlib.Path('executed').open('a') as f: f.write(rule+'\\n')\n"
        "pathlib.Path(out).write_text(json.dumps(report))\n"
    )
    output = corpus / "sql-duckdb.json"
    assert (
        run_global(
            corpus,
            "sql",
            output,
            [sys.executable, str(driver), "{rule}", "{out}"],
            runtime="fixture-duckdb",
        )
        == 0
    )
    report = json.loads(output.read_text())
    assert set(report["ruleDigests"]) == {"oba.first", "oba.second"}
    assert {r["ruleId"] for r in report["results"]} == {"oba.first", "oba.second"}
    assert (corpus / "executed").read_text().splitlines() == ["oba.first", "oba.second"]
    assert report["engine"] == "duckdb"
