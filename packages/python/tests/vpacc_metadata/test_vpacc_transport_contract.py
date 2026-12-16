"""Literal JSON boundary and exact-index probes, never a VPACC evaluator."""

from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path

import pandas as pd
import pytest

from scripts.vpacc_clock import coordinate_microseconds

ROOT = Path(__file__).resolve().parents[4]
EVIDENCE = ROOT / "docs/evidence/vpacc-native-contract-corrections/transport-contract"


def reject_constant(token):
    raise ValueError("Non-JSON identifier: " + token)


def test_raw_json_examples_preserve_tokens_without_eager_float_conversion():
    records = json.loads((EVIDENCE / "literal-examples.json").read_text())["examples"]
    for record in records:
        path = EVIDENCE / record["inputPath"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"]
        text = path.read_text()
        if record["id"] == "nan-identifier-is-invalid-json":
            with pytest.raises(ValueError, match="Non-JSON"):
                json.loads(
                    text, parse_float=Decimal, parse_int=Decimal, parse_constant=reject_constant
                )
        else:
            request = json.loads(
                text, parse_float=Decimal, parse_int=Decimal, parse_constant=reject_constant
            )
            assert "ruleId" in request
    overflow = json.loads("1e999", parse_float=Decimal)
    assert overflow.is_finite() and not math.isfinite(float(overflow))


def test_finite_underflow_preserves_signed_binary64_zero():
    assert float(Decimal("1e-999")) == 0
    assert math.copysign(1, float(Decimal("1e-999"))) == 1
    assert math.copysign(1, float(Decimal("-1e-999"))) == -1


def test_nanosecond_backed_datetimeindex_is_admitted_per_coordinate():
    index = pd.DatetimeIndex(["1970-01-01T00:00:00.000001Z", "1970-01-01T00:01:00.000001Z"])
    assert index.dtype.unit == "ns"
    assert [coordinate_microseconds(value) for value in index] == [1, 60_000_001]
