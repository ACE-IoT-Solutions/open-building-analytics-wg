"""Cross-native capture parity, not an expectation generator."""

import json
import os
import struct
from pathlib import Path
import pandas as pd
from open_building_analytics.openfdd_profile import evaluate_with_diagnostics

r = Path(os.environ["OBA_SOURCE_RECEIPT_DIR"])
requests = [json.loads(s) for s in (r / "overlay-requests.jsonl").read_text().splitlines()]
rust = [json.loads(s) for s in (r / "overlay-actual.jsonl").read_text().splitlines()]


def compare(a, b, path=""):
    if isinstance(a, dict):
        assert isinstance(b, dict) and a.keys() == b.keys(), (path, "keys", a.keys(), b.keys())
        for k, v in a.items():
            compare(v, b[k], path + "/" + k)
    elif isinstance(a, list):
        assert isinstance(b, list) and len(a) == len(b), (path, "arraylength")
        for i, (aa, bb) in enumerate(zip(a, b)):
            compare(aa, bb, path + f"/{i}")
    elif type(a) is bool:
        assert type(b) is bool and a is b, (path, a, b)
    elif isinstance(a, (int, float)):
        assert type(b) in (int, float) and struct.pack(">d", float(a)) == struct.pack(
            ">d", float(b)
        ), (path, a, b)
    else:
        assert type(a) is type(b) and a == b, (path, a, b)


assert len(requests) == len(rust) == 413
for index, (request, output) in enumerate(zip(requests, rust)):
    data = request["input"]
    frame = pd.DataFrame(
        data["columns"], index=pd.Index([str(v["value"]) for v in data["timestamps"]])
    )
    actual = evaluate_with_diagnostics(request["card"], frame, request["params"])
    try:
        compare(actual, output)
    except AssertionError as error:
        raise AssertionError((index, request["card"]["id"], error)) from error
print(
    json.dumps(
        {
            "cases": 413,
            "allFiveFieldsExact": True,
            "allDiagnosticsExact": True,
            "allSourceExecutionExact": True,
            "tolerance": 0,
            "newExpectedFiles": 0,
        }
    )
)
