"""Native capability claims match actual per-target Source dispatch."""

from copy import deepcopy
import json
from pathlib import Path
import sys

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from open_building_analytics import engine  # noqa: E402
from open_building_analytics.cards import describe, list_rules  # noqa: E402
from packages.axon import runner as axon  # noqa: E402
from packages.cdl.generator import run as cdl  # noqa: E402
from packages.cdl.transport import InputError  # noqa: E402
from packages.sql.harness import run as sql  # noqa: E402
from conformance.tests.schedule_runtime_admission_support import IDS as SCHEDULE_IDS  # noqa: E402

RESET_TRIM_IDS = {"openfdd.reset-1", "openfdd.trim-1"}
VPACC_IDS = {"vpacc.airflow", "vpacc.zone-temperature", "vpacc.reheat-differential"}
ECONOMIZER_IDS = {f"openfdd.econ-{number}" for number in range(1, 7)}
SOURCE_IDS = {f"openfdd.fc{number}" for number in range(1, 16)}
APAR_IDS = {f"apar.r{number:02}" for number in range(1, 29)}
AIRCX_IDS = {
    row["conditionId"]
    for row in json.loads((ROOT / "spec/aircx/registry.json").read_text())["conditions"]
}
SCREENING_IDS = {
    "openfdd." + slug
    for slug in ("ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1")
}


def assert_exact_sql_card(identifier):
    import hashlib
    from scripts import apar_sql_custody, vpacc_sql_custody, aircx_sql_custody, source_sql_custody

    family, name = identifier.split(".", 1)
    owner = {
        "apar": apar_sql_custody,
        "vpacc": vpacc_sql_custody,
        "aircx": aircx_sql_custody,
        "openfdd": source_sql_custody,
    }[family]
    relative = "rules/" + family + "/" + name + "/card.yaml"
    row = owner.inventory(ROOT)[relative]
    assert hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() == row["proposed"]


def test_metadata_catalogs_include_all_definitions_with_explicit_capabilities():
    from conformance.tests.reset_trim_admission_support import prove_admission

    prove_admission(ROOT)
    identifiers = set(list_rules())
    from conformance.condenser_water_protocol import RULES as PRIMARY_CW_IDS

    assert set(PRIMARY_CW_IDS) <= identifiers
    from conformance.tests.later_admission_support import admitted_cards

    later = {json.loads((ROOT / path).read_bytes())["id"] for path in admitted_cards(ROOT)}
    assert len(later) == 6 and later <= identifiers
    assert len(identifiers - set(PRIMARY_CW_IDS) - later) == 118
    maintained = {
        json.loads(path.read_text())["id"] for path in (ROOT / "rules").rglob("card.yaml")
    }
    assert identifiers == maintained
    assert len(SOURCE_IDS) == 15 and len(APAR_IDS) == 28 and len(AIRCX_IDS) == 17
    assert set(engine.PREDICATES) == {f"g36.mzvav.fc{n:02}" for n in range(1, 16)} | {
        "oba.sensor.flatline"
    }
    existing = SOURCE_IDS | set(engine.PREDICATES)
    assert len(existing) == 31
    assert existing | APAR_IDS <= identifiers
    assert (
        {
            identifier
            for identifier in identifiers
            if describe(identifier)["implementations"]["python"]["status"] != "not_implemented"
        }
        == existing
        | APAR_IDS
        | SCREENING_IDS
        | AIRCX_IDS
        | ECONOMIZER_IDS
        | VPACC_IDS
        | RESET_TRIM_IDS
        | SCHEDULE_IDS
    )
    assert (
        len(
            existing
            | APAR_IDS
            | SCREENING_IDS
            | AIRCX_IDS
            | ECONOMIZER_IDS
            | VPACC_IDS
            | RESET_TRIM_IDS
            | SCHEDULE_IDS
        )
        == 97
    )
    for identifier in SCREENING_IDS:
        card = describe(identifier)
        assert card == sql.describe(identifier) == axon.describe(ROOT, identifier)
        assert (
            card["pipeline"]["sourceScreening"]["id"]
            == "openfdd-ahu-screening-postgres-16b34032-v1"
        )
        for language, entry in card["implementations"].items():
            if language in {"python", "rust", "sql", "r"}:
                assert entry["status"] == "implemented" and (ROOT / entry["path"]).is_file()
                if language == "sql":
                    from scripts.firstsix_sql_custody import sql_capability

                    assert entry == sql_capability(identifier)
                elif language == "r":
                    from scripts.r_screening_admission import capability as r_capability

                    assert entry == r_capability()
            else:
                assert entry["status"] == "not_implemented" and entry["path"] is None
    from packages.sql.harness.aircx import validate_batch

    sql_ids = VPACC_IDS | (AIRCX_IDS if validate_batch(ROOT) == "positive" else set())
    from scripts.source_sql_schema import metadata_phase

    if metadata_phase(ROOT) == "proposed":
        sql_ids |= ECONOMIZER_IDS | RESET_TRIM_IDS | SCHEDULE_IDS
    for identifier in AIRCX_IDS | ECONOMIZER_IDS | VPACC_IDS | RESET_TRIM_IDS | SCHEDULE_IDS:
        card = describe(identifier)
        assert card == sql.describe(identifier) == axon.describe(ROOT, identifier)
        assert card["status"] == "draft" and card["specVersion"] == "0.4.0"
        for language, entry in card["implementations"].items():
            if language in {"python", "rust", "r"} or (language == "sql" and identifier in sql_ids):
                assert entry["status"] == "implemented" and (ROOT / entry["path"]).is_file()
                if language == "r" and identifier in VPACC_IDS | AIRCX_IDS:
                    assert entry["path"] == (
                        "packages/r/R/vpacc-api.R"
                        if identifier in VPACC_IDS
                        else "packages/r/R/aircx-api.R"
                    )
                elif (
                    language == "sql"
                    and identifier in ECONOMIZER_IDS | RESET_TRIM_IDS | SCHEDULE_IDS
                ):
                    assert_exact_sql_card(identifier)
                elif language == "r":
                    from scripts.r12_card_custody import historical_bytes

                    relative = "rules/openfdd/" + identifier.removeprefix("openfdd.") + "/card.yaml"
                    assert (
                        json.loads(historical_bytes(ROOT, relative))["implementations"]["r"][
                            "status"
                        ]
                        == "not_implemented"
                    )
                elif language == "sql":
                    assert_exact_sql_card(identifier)
            else:
                assert entry["status"] == "not_implemented" and entry["path"] is None
    for identifier in APAR_IDS:
        card = describe(identifier)
        assert card == sql.describe(identifier) == axon.describe(ROOT, identifier)
        assert card["specVersion"] == "0.4.0" and card["status"] == "draft"
        for language, entry in card["implementations"].items():
            if language in {"python", "rust", "r", "axon", "sql"}:
                assert entry["status"] == "implemented"
                assert (ROOT / entry["path"]).is_file()
                if language == "r":
                    assert entry["path"] == "packages/r/R/apar-api.R"
                if language == "axon":
                    assert entry["path"] == "packages/axon/native/apar/api.axon"
                if language == "sql":
                    assert_exact_sql_card(identifier)
            else:
                assert entry["status"] == "not_implemented" and entry["path"] is None
    assert {card["id"] for card in sql.catalog_cards()} == identifiers
    assert {card["id"] for card in axon.catalog_cards(ROOT)} == identifiers
    assert set(cdl.registry(ROOT)) == identifiers
    for identifier in SOURCE_IDS:
        card = describe(identifier)
        assert card == sql.describe(identifier) == axon.describe(ROOT, identifier)
        assert card["specVersion"] == "0.3.0"
        assert card["status"] == "draft"
        for language, implementation in card["implementations"].items():
            if language in {"python", "rust", "sql", "r", "axon"}:
                assert implementation["status"] == "implemented"
                assert (ROOT / implementation["path"]).is_file()
            else:
                assert implementation["status"] == "not_implemented"
                assert implementation["path"] is None
        assert card["implementations"]["cdl"]["expressible"] is False


@pytest.mark.parametrize("identifier", sorted(SOURCE_IDS))
def test_target_specific_refusals_precede_canonical_input_processing(identifier):
    card = describe(identifier)
    # Intentionally malformed observations/parameters prove early capability refusal.
    from packages.sql.openfdd_profile.transport import ProfileError

    with pytest.raises(ProfileError) as unsupported:
        sql.evaluate(card, [], {"not_a_parameter": True}, engine="duckdb")
    assert unsupported.value.code == "unsupported_engine"
    absent = deepcopy(card)
    absent["implementations"]["python"]["status"] = "not_implemented"
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(engine, "describe", lambda _: absent)
        with pytest.raises(NotImplementedError, match="not_implemented"):
            engine.run(identifier, pd.DataFrame(), {"not_a_parameter": True})
    with pytest.raises(InputError) as error:
        cdl.bind(card, "metadata-only", [], {})
    assert error.value.record["code"] == "not_implemented"


def test_unknown_claimed_kernel_cannot_be_silently_treated_as_unimplemented(monkeypatch):
    card = deepcopy(describe("g36.mzvav.fc01"))
    card["id"] = "example.claimed"
    monkeypatch.setattr(engine, "describe", lambda _: card)
    with pytest.raises(NotImplementedError, match="example.claimed"):
        engine.run(card["id"], pd.DataFrame())
    with pytest.raises(NotImplementedError, match="example.claimed"):
        sql.evaluate(card, [], {})


def test_agent_assets_preserve_source_contract_and_compatibility_bytes():
    import json
    from scripts.agent_assets import build_agent_assets

    catalog = {
        "schemaVersion": "1.1.0",
        "specVersion": "0.3.0",
        "rules": [],
        "languages": [],
        "links": {},
        "provenance": {},
    }
    site = {
        "title": "OBA",
        "sourceRepository": "https://example.invalid/source",
        "canonicalUrl": "https://example.invalid/oba/",
    }
    assets = build_agent_assets(ROOT, catalog, site)
    for relative in [
        "spec/compatibility.json",
        "spec/staged-operands.md",
        "spec/profiles/openfdd-postgres-16b34032-v1/registry.json",
        "docs/evidence/openfdd-profile-proposal/profile-proposal.md",
    ]:
        assert assets[relative] == (ROOT / relative).read_bytes()
    index = json.loads(assets["spec/index.json"])
    assert index["sourceProfileContract"] == (
        "../docs/evidence/openfdd-profile-proposal/profile-proposal.md"
    )
    assert b"CSV playground parses and evaluates locally" in assets["agent-guide.html"]


def test_direct_source_duckdb_cli_refuses_without_writing_assessment(tmp_path):
    import subprocess

    output = tmp_path / "must-not-exist.json"
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "packages/sql/harness/run.py"),
            "--engine",
            "duckdb",
            "--rules",
            "openfdd.fc1",
            "--out",
            str(output),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "unsupported_engine" in result.stderr
    assert not output.exists()
