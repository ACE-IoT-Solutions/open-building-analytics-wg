"""Retention regression against frozen 7b25a56; independent hand authority is separate."""

import hashlib
import importlib.util
import math
import struct
from copy import deepcopy
from pathlib import Path

import pytest

from conformance.unitary_szvav import cases
from open_building_analytics.unitary_szvav import public, runtime
from open_building_analytics.unitary_szvav.admission import RULES, admit

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = Path(__file__).parent / "fixtures/szvav_runtime_7b25a56.py"


def frozen():
    spec = importlib.util.spec_from_file_location(
        "open_building_analytics.unitary_szvav.frozen_retention", FIXTURE
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def exact(a, b):
    if isinstance(a, (int, float)) and not isinstance(a, bool):
        assert isinstance(b, (int, float)) and not isinstance(b, bool)
        assert struct.pack(">d", a) == struct.pack(">d", b)
    elif isinstance(a, dict):
        assert a.keys() == b.keys()
        for key in a:
            exact(a[key], b[key])
    elif isinstance(a, (list, tuple)):
        assert type(a) is type(b) and len(a) == len(b)
        for x, y in zip(a, b, strict=True):
            exact(x, y)
    else:
        assert type(a) is type(b) and a == b


def test_frozen_source_pin():
    assert (
        hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
        == "bdf1a88dcfdec637c98f0973c88d9679a10c7193fc409244c684f617ce8fc463"
    )


def test_all_independent_hand_cases_also_match_frozen_runtime():
    old = frozen()
    for case in cases(ROOT):
        exact(case["expected"], public.evaluate_request(case["ruleId"], case["request"]))
        rule = RULES[case["ruleId"]]
        admitted = admit(rule, case["request"])
        exact(old.evaluate(rule, deepcopy(admitted)), runtime.evaluate(rule, admitted))


@pytest.mark.parametrize(
    "window", [0.0, 0.125, 60.0, 60.25, 120.0, 3600.25, 1e308, math.inf, math.nan]
)
@pytest.mark.parametrize("condition", [2, 4])
@pytest.mark.parametrize("reset", [False, True])
def test_adversarial_bounded_equivalence(window, condition, reset):
    # Exercise retention directly after admission, including defensive nonfinite cutoffs.
    case = next(c for c in cases(ROOT) if c["ruleId"] == f"g36.szvav.fc{condition:02}")
    rule = RULES[case["ruleId"]]
    admitted = list(admit(rule, case["request"]))
    d, _, p, windows, _, _, _ = admitted
    count = 190
    d["columns"] = {k: [v[0]] * count for k, v in d["columns"].items()}
    cols = d["columns"]
    cols["H"] = [100 if i % 2 == 0 else 0 for i in range(count)]
    cols["C"] = [0] * count
    cols["D"] = [20 if i % 2 == 0 else 50 for i in range(count)]
    cols["E"] = [20] * count
    cols["proof"] = [1] * count
    cols["M"] = [(-1 if i % 2 else 1) * 1.7e308 for i in range(count)]
    cols["R"] = [-0.0 if i % 2 else 0.0 for i in range(count)]
    cols["mode"] = [-3600.0] * count
    micros = [i * 60000000 for i in range(count)]
    if reset:
        cols["M"][70] = None
        cols["proof"][100] = 0
        cols["proof"][110] = None
        cols["H"][120] = None
        micros = [t + (60000000 if i >= 140 else 0) for i, t in enumerate(micros)]
    admitted[5] = micros
    d["timestampsUtc"] = [str(t) for t in micros]  # runtime copies these opaque labels
    for key in windows:
        windows[key] = window
    p.update(testModeStartedAt=30.25, testModeDurationSeconds=3600.125, modeDelaySeconds=30.125)
    exact(
        frozen().evaluate(rule, deepcopy(tuple(admitted))), runtime.evaluate(rule, tuple(admitted))
    )
