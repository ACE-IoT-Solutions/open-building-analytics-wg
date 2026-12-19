"""UNEXECUTED installed profile runner; primitives/opaque bytes precede comparison."""

import json
import importlib.metadata
from pathlib import Path
from typing import Any
import os
import pickle
import platform
import struct
import warnings
from datetime import datetime, timedelta, timezone


def durable(path, body):
    with path.open("xb") as stream:
        stream.write(body)
        stream.flush()
        os.fsync(stream.fileno())


def save(path, value):
    durable(path, (json.dumps(value, indent=2) + "\n").encode())


def decode(value):
    if type(value) is dict:
        if value.get("kind") == "number":
            return struct.unpack(">d", bytes.fromhex(value["float64Bits"]))[0]
        if value.get("kind") == "string":
            return value["value"]
        return {k: decode(v) for k, v in value.items()}
    if type(value) is list:
        return [decode(v) for v in value]
    return value


def materialize(recipe):
    import pandas as pd

    index = pd.DatetimeIndex(
        [
            datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=s)
            for s in recipe["indexSeconds"]
        ],
        name=recipe.get("indexName"),
        dtype="datetime64[us, UTC]",
    )
    rows = decode(recipe["rows"])
    keys = list(dict.fromkeys(k for row in rows for k in row))
    return pd.DataFrame(
        {k: pd.Series([row.get(k) for row in rows], index=index, dtype=object) for k in keys},
        index=index,
    )


def execute(root, manifest, out):
    import open_building_analytics.zone_comfort as installed
    from open_building_analytics.zone_comfort import evaluate_zone_comfort, preflight
    from open_building_analytics import __version__
    from conformance.zone_comfort import checked
    from conformance.zone_comfort_compare import compare

    out.mkdir(exist_ok=False, parents=True)
    results, diagnostics = [], []
    for case in manifest["cases"]:
        request = checked(root, case["request"])
        expected = checked(root, case["expected"])
        name = case["caseId"]
        save(out / (name + ".constructor-arguments.json"), request)
        actual = error = None
        source: Any = None
        with warnings.catch_warnings(record=True) as recorded:
            warnings.simplefilter("always")
            try:
                preflight(request["ruleId"])  # Physical availability before ANY frame construction.
                actual_contract = (
                    Path(installed.__file__).parent / "source/_generated/contract.json"
                ).read_bytes()
                expected_contract = (
                    root
                    / "packages/python/src/open_building_analytics/zone_comfort/source/_generated/contract.json"
                ).read_bytes()
                if actual_contract != expected_contract:
                    raise ValueError(
                        "Actual installed zone artifact differs from report source authority"
                    )
                inp = request["input"]
                binding = request["bindingRecipe"]
                source = materialize(inp)
                weather = materialize(inp["weather"]) if "weather" in inp else None
                actual = evaluate_zone_comfort(
                    request["ruleId"],
                    source,
                    binding=binding["binding"],
                    params_by_rule={request["ruleId"]: inp["parameters"]},
                    weather_frame=weather,
                    weather_binding=binding.get("weatherBinding"),
                    equipment_id="ZONE-1",
                    equipment_kind=inp["equipmentKind"],
                    equipment_type=inp["equipmentType"],
                    poll_seconds=inp["pollSeconds"],
                    apply_quality=inp["applyQuality"],
                )
            except BaseException as caught:
                error = caught
            durable(
                out / (name + ".opaque.pickle"),
                pickle.dumps(dict(actual=actual, error=error, warnings=list(recorded)), protocol=5),
            )
            save(
                out / (name + ".errors-warnings.json"),
                dict(
                    error=None
                    if error is None
                    else dict(type=type(error).__qualname__, message=str(error)),
                    warnings=[str(w.message) for w in recorded],
                ),
            )
        if error is not None:
            raise error
        compare(actual, expected, source.index)
        results.append(
            dict(
                ruleId=case["ruleId"],
                caseId=name,
                level=2,
                **{"pass": True},
                differences=[],
                implementationVersion=__version__,
                runtimeVersion="Python"
                + platform.python_version()
                + ";"
                + ";".join(
                    n + "=" + importlib.metadata.version(n)
                    for n in ("pandas", "numpy", "python-dateutil")
                ),
            )
        )
        diagnostics.append(
            dict(
                ruleId=case["ruleId"], caseId=name, opaquePath=str(out / (name + ".opaque.pickle"))
            )
        )
    return results, diagnostics
