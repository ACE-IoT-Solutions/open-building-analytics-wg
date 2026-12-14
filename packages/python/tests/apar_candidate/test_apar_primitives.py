"""Independent frozen pointwise/classifier witnesses, not generated expectations."""

import json
from pathlib import Path

import pytest

from open_building_analytics.apar import classify_context, normalize_commands
from open_building_analytics.apar.predicates import predicate

ROOT = Path(__file__).resolve().parents[4]
INTAKE = ROOT / "docs/evidence/apar-intake"
CONTEXT = json.loads((INTAKE / "context-oracles.json").read_text())
SUPPLIED = json.loads((INTAKE / "supplied-mode-oracles.json").read_text())
SCALAR = json.loads((INTAKE / "raw-comparison-oracles.json").read_text())
PROJECTION = json.loads((INTAKE / "fixture-projection.json").read_text())[
    "scalarSymbolsToParameters"
]


@pytest.mark.parametrize("case", CONTEXT["cases"], ids=lambda c: c["id"])
def test_frozen_current_classifier(case):
    row = case["input"]
    actual = classify_context(row["occupied"], row["hc"], row["cc"], row["dmp"], row["minimum"])
    assert actual == case["expected"]


@pytest.mark.parametrize("case", SUPPLIED["cases"], ids=lambda c: c["id"])
def test_frozen_supplied_context(case):
    row = case["input"]
    actual = classify_context(row["occupied"], supplied_mode=row["mode"], supplied=True)
    assert actual == case["expected"]


@pytest.mark.parametrize("case", SCALAR["cases"], ids=lambda c: c["id"])
def test_frozen_pointwise_comparison(case):
    params = {
        PROJECTION[name]: value
        for name, value in SCALAR["parameters"].items()
        if name in PROJECTION
    }
    values = {"co": SCALAR["parameters"]["co"], **case["processedOperands"]}
    raw, eligibility = predicate(case["rule"], values, params, values.get("modeTransitionCount", 0))
    assert raw == case["expectedComparison"]
    assert eligibility is True


def test_normalizer_is_explicit_and_unclamped():
    assert normalize_commands(50, 0, 0, 20) == ({"h": 0.5, "c": 0.0, "d": -0.25}, None)
