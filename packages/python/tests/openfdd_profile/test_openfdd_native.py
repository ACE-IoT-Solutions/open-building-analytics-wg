"""Only frozen pre-native source oracles; no expectation generation in these tests."""

from pathlib import Path
import json
import os
from typing import Any, cast
import pandas as pd
import pytest
from open_building_analytics.openfdd_profile import evaluate, evaluate_with_diagnostics

ROOT = Path(__file__).resolve().parents[4]
CORPUS = Path(os.environ.get("OBA_SOURCE_CORPUS_ROOT", ROOT))
SUPPLEMENT = os.environ.get("OBA_SOURCE_SUPPLEMENT_ROOT")
CASES: list[tuple[Path, Path]] = []
CARDS: dict[str, Path] = {}
for directory in sorted((CORPUS / "rules/openfdd").glob("*/card.yaml")):
    card = json.loads(directory.read_text())
    if card["pipeline"].get("profile", {}).get("id") != "openfdd-postgres-16b34032-v1":
        continue
    CARDS[card["id"]] = directory
    CASES.extend((directory, path) for path in directory.parent.glob("vectors/*/case.json"))
    if SUPPLEMENT:
        extra = Path(SUPPLEMENT) / "rules/openfdd" / directory.parent.name
        CASES.extend((directory, path) for path in extra.glob("vectors/*/case.json"))
assert len(CARDS) == 15, "Configure complete frozen source corpus via OBA_SOURCE_CORPUS_ROOT"
assert len(CASES) == 413, "Native admission requires original369 plus independent44 supplement"
assert len({(card, case.parent.name) for card, case in CASES}) == 413


def frame(path: Path) -> pd.DataFrame:
    data = pd.read_csv(path, float_precision=cast(Any, "round_trip"))
    data.index = data.pop("timestamp_utc")
    return data


@pytest.mark.parametrize(
    "card_path,case_path",
    CASES,
    ids=[f"{card.parent.name}/{case.parent.name}" for card, case in CASES],
)
def test_frozen_source_oracle(card_path: Path, case_path: Path):
    card = json.loads(card_path.read_text())
    case = json.loads(case_path.read_text())
    expected = json.loads((case_path.parent / "expected.json").read_text())
    overrides = dict(case["params"])
    if case["pollSeconds"] is not None:
        overrides["pollSeconds"] = case["pollSeconds"]
    actual = evaluate(card, frame(case_path.parent / "input.csv"), overrides)
    assert actual == expected
    captured = evaluate_with_diagnostics(card, frame(case_path.parent / "input.csv"), overrides)
    assert {key: captured[key] for key in expected} == expected
    assert captured["sourceExecution"]["version"] == "oba-source-execution-v1"
