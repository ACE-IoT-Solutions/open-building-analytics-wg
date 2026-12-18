"""Exact six-economizer R12 inversion for older catalog hashes; no evaluator."""

import json
from pathlib import Path
import shutil

import pytest

from conformance.tests.schedule_runtime_admission_support import r12_paths
from scripts.r12_card_custody import EVIDENCE, historical_bytes

ROOT = Path(__file__).resolve().parents[2]
MEMBER = "rules/openfdd/econ-1/card.yaml"
REFUSALS: tuple[type[Exception], ...] = (ValueError, OSError)


@pytest.fixture
def context(tmp_path):
    for path in r12_paths(ROOT) + [ROOT / MEMBER]:
        target = tmp_path / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    return tmp_path


def test_original_and_exact_reviewed_current_share_historical_bytes(context):
    expected = (context / EVIDENCE / "before" / MEMBER).read_bytes()
    assert historical_bytes(context, MEMBER) == expected
    (context / MEMBER).write_bytes(expected)
    assert historical_bytes(context, MEMBER) == expected


@pytest.mark.parametrize(
    "mutation", ["whitespace", "science", "other-language", "index", "before", "after", "missing"]
)
def test_unknown_change_cannot_receive_r12_historical_exception(context, mutation):
    path = context / MEMBER
    if mutation in {"before", "after", "missing"}:
        path = context / EVIDENCE / ("before" if mutation == "before" else "proposed") / MEMBER
    elif mutation == "index":
        path = context / EVIDENCE / "proposal.json"
    elif mutation in {"science", "other-language"}:
        card = json.loads(path.read_bytes())
        if mutation == "science":
            card["title"] += " changed"
        else:
            card["implementations"]["python"]["notes"] += " changed"
        path.write_text(json.dumps(card))
    if mutation == "missing":
        path.unlink()
    elif mutation not in {"science", "other-language"}:
        path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(REFUSALS):
        historical_bytes(context, MEMBER)
