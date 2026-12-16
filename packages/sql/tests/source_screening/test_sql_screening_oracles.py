"""Unmodified independent public/private literals through actual PostgreSQL science."""

import json
import os
from pathlib import Path

import psycopg
import pytest

from packages.sql.source_screening import api, binding, codec
from packages.sql.source_screening.conformance import execute_fixture, compare

ROOT = Path(__file__).resolve().parents[4]
DSN = os.environ.get("OBA_POSTGRES_DSN")


def cases():
    result = []
    for slug in binding.SLUGS:
        for path in sorted((ROOT / "rules/openfdd" / slug / "vectors").glob("*/case.json")):
            result.append(("public", "openfdd." + slug, path.parent))
    index = json.loads(
        (ROOT / "docs/evidence/source-screening-native-admission/fixture-custody.json").read_bytes()
    )
    result.extend(
        ("private:" + r["category"], r["ruleId"], ROOT / r["path"]) for r in index["fixtures"]
    )
    assert len(result) == 342
    return result


@pytest.fixture(scope="module")
def admitted(tmp_path_factory):
    target = tmp_path_factory.mktemp("six-sql-cards")
    for slug in binding.SLUGS:
        card = json.loads((ROOT / "rules/openfdd" / slug / "card.yaml").read_bytes())
        card["implementations"]["sql"].update(
            status="implemented", path=binding.implementation_path(card["id"])
        )
        path = target / "rules/openfdd" / slug / "card.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(card))
    return target


@pytest.mark.skipif(not DSN, reason="OBA_POSTGRES_DSN required for native PG17 conformance")
@pytest.mark.parametrize(
    "lane,rule_id,folder", cases(), ids=lambda v: v.name if isinstance(v, Path) else v
)
def test_full_literal_envelope(lane, rule_id, folder, admitted):
    expected = json.loads((folder / "expected.json").read_bytes())
    actual = execute_fixture(folder, rule_id=rule_id, root=admitted, dsn=DSN)
    assert not compare(actual, expected), (lane, rule_id, folder.name, compare(actual, expected))


@pytest.mark.skipif(not DSN, reason="OBA_POSTGRES_DSN required for native PG17 conformance")
def test_codec_cannot_perform_detector_science_and_connection_is_closed(admitted, monkeypatch):
    def forbidden(*_, **__):
        raise AssertionError("Detector calculations must execute in source SQL")

    for name in ["confirmation_reached", "forward_intervals", "numeric_sum", "rss_threshold"]:
        monkeypatch.setattr(codec, name, forbidden)
    folder = ROOT / "packages/python/tests/source_screening/fixtures/original/ahu-satdev/fault"
    case = json.loads((folder / "case.json").read_bytes())
    from packages.sql.source_screening.transport import read_csv

    stamps, columns = read_csv(folder / "input.csv")
    actual, proof = api.evaluate_with_diagnostics(
        case["ruleId"],
        stamps,
        columns,
        {**case["params"], "pollSeconds": case["pollSeconds"]},
        screening_binding=case["binding"],
        root=admitted,
        dsn=DSN,
    )
    assert not compare(actual, json.loads((folder / "expected.json").read_bytes()))
    assert proof["originalCTEsPreservedExceptPassthrough"] is True
    assert proof["transactionRolledBack"] is True
    assert DSN is not None
    with psycopg.connect(DSN) as database:
        row = database.execute(
            "SELECT count(*) FROM pg_stat_activity WHERE pid=%s", [proof["backendPid"]]
        ).fetchone()
        assert row is not None
        assert row[0] == 0
        database.rollback()
