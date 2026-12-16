"""Frozen typed parameter/column/precedence assertions; no candidate-generated expected data."""

from copy import deepcopy
import json
import os
from pathlib import Path
from typing import Any

import pytest

from packages.sql.source_screening import api, binding, transport

ROOT = Path(__file__).resolve().parents[4]
DSN = os.environ.get("OBA_POSTGRES_DSN")
ADMISSION = ROOT / "docs/evidence/openfdd-ahu-screening-admission"


def records():
    result: list[tuple[str, str | None, Any]] = []
    for path in sorted((ADMISSION / "parameter-admission-controls").glob("*.json")):
        if path.name != "index.json":
            result.extend(
                ("parameters", path.stem, item)
                for item in json.loads(path.read_bytes())["controls"]
            )
    result.extend(
        ("columns", None, item)
        for item in json.loads((ADMISSION / "column-admission-controls.json").read_bytes())[
            "controls"
        ]
    )
    result.extend(
        ("typed", None, json.loads(line))
        for line in (
            ROOT / "docs/evidence/source-screening-rust-config-overlay/hand-controls-v2.jsonl"
        )
        .read_text()
        .splitlines()
    )
    assert len(result) == 117
    return result


def base(slug):
    folder = ROOT / "packages/python/tests/source_screening/fixtures/original" / slug / "fault"
    case = json.loads((folder / "case.json").read_bytes())
    stamps, columns = transport.read_csv(folder / "input.csv")
    return dict(
        id=case["ruleId"],
        input=dict(timestamps=stamps, columns=columns),
        params={**case["params"], "pollSeconds": case["pollSeconds"]},
        screeningBinding=case["binding"],
    )


@pytest.fixture(scope="module")
def cards(tmp_path_factory):
    root = tmp_path_factory.mktemp("six-sql-control-cards")
    for slug in binding.SLUGS:
        card = json.loads((ROOT / "rules/openfdd" / slug / "card.yaml").read_bytes())
        card["implementations"]["sql"].update(
            status="implemented", path=binding.implementation_path(card["id"])
        )
        path = root / "rules/openfdd" / slug / "card.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(card))
    return root


@pytest.mark.parametrize(
    "lane,slug,record", records(), ids=lambda v: v.get("id") if type(v) is dict else v
)
def test_frozen_typed_control(lane, slug, record, cards):
    expected = record["expected"]
    if lane == "parameters":
        request = base(slug)
        request["params"][record["parameter"]] = record["value"]
    elif lane == "columns":
        request = base(record["baseFixture"].split("/rules/")[1].split("/")[0])
        request["input"]["columns"].pop(record["deleteColumn"])
    else:
        request = deepcopy(record["request"])
    refusal = "code" in expected or expected.get("errorAny") or expected.get("accepted") is False
    if not DSN and not refusal:
        pytest.skip("OBA_POSTGRES_DSN needed for successful source SQL controls")
    stamps = [
        t["value"] if type(t) is dict and t.get("kind") in {"Utc", "Seconds"} else t
        for t in request["input"]["timestamps"]
    ]
    try:
        result = api.evaluate(
            request["id"],
            stamps,
            request["input"]["columns"],
            request["params"],
            screening_binding=request["screeningBinding"],
            root=cards,
            dsn=DSN,
        )
    except binding.ScreeningSQLError as error:
        assert refusal, (record["id"], error.code, error.path)
        if "code" in expected:
            assert error.code == expected["code"], record["id"]
        if "path" in expected:
            assert error.path == expected["path"], record["id"]
    else:
        assert not refusal, record["id"]
        if "reason" in expected:
            assert result["summary"]["reason"] == expected["reason"]
        if "rawAll" in expected:
            assert all(v is expected["rawAll"] for v in result["raw"])
        if expected.get("sourceNull"):
            assert result["sourceSummary"] is None
