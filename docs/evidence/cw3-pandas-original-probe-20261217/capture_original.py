"""FIRST original-only probe driver. Authoring this file does not run an oracle."""

import argparse
import dataclasses
import hashlib
import json
import math
import sys
import warnings
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(args):
    # All scientific imports are below the explicit execution/first-directory guard.
    import numpy as np
    import open_fdd
    import pandas as pd
    from open_fdd.parity.pandas_ref import pandas_rule_result
    from open_fdd.rules import RULES_BY_ID
    from open_fdd.rules.base import _eligible_hold_seconds
    from open_fdd.rules.operational_gate import resolve_operational_mask
    from open_fdd.rules.runner import _params_for_rule, run_cookbook_rule

    expected_root = args.installed_package.resolve()
    assert Path(open_fdd.__file__).resolve().parent == expected_root
    assert pd.__version__ == "3.1.1" and np.__version__ == "2.5.5"
    assert np.geterr() == {"divide": "warn", "over": "warn", "under": "ignore", "invalid": "warn"}
    index = json.loads(args.index.read_bytes())
    state = {
        "python": sys.version,
        "executable": sys.executable,
        "sysPath": sys.path,
        "openFddPackage": str(expected_root),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "numpyGeterr": np.geterr(),
        "warningsFiltersBefore": repr(warnings.filters),
        "sourceCommit": index["sourceCommit"],
        "inputIndexSha256": digest(args.index),
        "calls": [],
        "scope": "original pandas only; no SQL/native candidate calls",
    }
    assert not any(key.startswith("CUSTOM-") for key in RULES_BY_ID)

    def encode(value):
        if value is None or value is pd.NA or value is pd.NaT:
            return {"type": type(value).__name__, "value": None}
        if isinstance(value, (bool, str, int)):
            return value
        if isinstance(value, float):
            return {
                "type": "float",
                "hex": value.hex(),
                "decimal": repr(value),
                "finite": math.isfinite(value),
            }
        if isinstance(value, pd.Timestamp):
            return {"type": "Timestamp", "iso": value.isoformat(), "unit": value.unit}
        if isinstance(value, pd.Index):
            return {
                "type": type(value).__name__,
                "dtype": str(value.dtype),
                "name": encode(value.name),
                "values": [encode(v) for v in value],
            }
        if isinstance(value, pd.Series):
            return {
                "type": "Series",
                "dtype": str(value.dtype),
                "name": encode(value.name),
                "index": encode(value.index),
                "values": [encode(v) for v in value],
            }
        if isinstance(value, pd.DataFrame):
            return {
                "type": "DataFrame",
                "index": encode(value.index),
                "columns": [
                    {"label": encode(k), "series": encode(value[k])} for k in value.columns
                ],
                "attrs": encode(value.attrs),
            }
        if isinstance(value, np.generic):
            return {"type": str(value.dtype), "value": encode(value.item())}
        if isinstance(value, np.ndarray):
            return {
                "type": "ndarray",
                "dtype": str(value.dtype),
                "shape": list(value.shape),
                "flat": [encode(v) for v in value.flat],
            }
        if dataclasses.is_dataclass(value):
            return {
                "type": type(value).__name__,
                "fields": {
                    field.name: encode(getattr(value, field.name))
                    for field in dataclasses.fields(value)
                },
            }
        if isinstance(value, dict):
            return {"type": "dict", "entries": [[encode(k), encode(v)] for k, v in value.items()]}
        if isinstance(value, (list, tuple)):
            return {"type": type(value).__name__, "values": [encode(v) for v in value]}
        raise TypeError(
            f"Uncaptured original output type {type(value).__module__}.{type(value).__name__}"
        )

    def frame(recipe):
        kind = recipe["indexKind"]
        idx = (
            pd.RangeIndex(len(recipe["index"]))
            if kind == "range"
            else pd.DatetimeIndex(recipe["index"], name="timestamp_utc")
        )
        value = pd.DataFrame(
            {
                name: pd.Series(cells, index=idx, dtype=recipe["columnDtypes"][name])
                for name, cells in recipe["columns"].items()
            },
            index=idx,
        )
        value.attrs.update(
            {
                "equipment_id": recipe["equipmentId"],
                "equipment_type": "CHILLER",
                "run_proof_resolved": recipe["runProofResolved"],
            }
        )
        return value

    def call(stage, function):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                value = function()
            except Exception as exc:  # Preserve original error class/message, not a fabricated ABI.
                value = None
                outcome = {
                    "kind": "exception",
                    "class": type(exc).__name__,
                    "module": type(exc).__module__,
                    "message": str(exc),
                }
            else:
                # A capture-format failure is a harness error, never an upstream refusal.
                outcome = {"kind": "return", "value": encode(value)}
        outcome["warnings"] = [
            {
                "category": item.category.__name__,
                "message": str(item.message),
                "filename": item.filename,
                "line": item.lineno,
            }
            for item in caught
        ]
        state["calls"].append(stage)
        return value, outcome

    for entry in index["entries"]:
        path = args.index.parent.parent / entry["path"]
        assert digest(path) == entry["sha256"] and path.stat().st_size == entry["bytes"]
        item = json.loads(path.read_bytes())
        recipe, rule_id = item["frame"], item["sourceRuleId"]
        rule = RULES_BY_ID[rule_id]
        supplied = recipe["parameters"]
        effective = _params_for_rule(rule, {rule_id: supplied})
        observed = {
            "input": entry,
            "registeredDefaults": encode(rule.defaults()),
            "effectiveRunnerParameters": encode(effective),
            "frameBefore": encode(frame(recipe)),
        }
        compute, observed["compute"] = call(
            entry["caseId"] + "/compute",
            lambda: rule.compute(frame(recipe), effective, recipe["pollSeconds"]),
        )
        active, observed["physicalGate"] = call(
            entry["caseId"] + "/physical-gate",
            lambda: resolve_operational_mask(
                frame(recipe),
                rule_id,
                poll_seconds=recipe["pollSeconds"],
                params=effective,
                gate_enabled=True,
            ),
        )
        holds, observed["holds"] = call(
            entry["caseId"] + "/holds", lambda: _eligible_hold_seconds(frame(recipe).index)
        )
        result, observed["parity"] = call(
            entry["caseId"] + "/official-parity",
            lambda: pandas_rule_result(
                rule_id, frame(recipe), None, recipe["pollSeconds"], supplied
            ),
        )
        product = None
        if recipe.get("additionalProductQualityArm"):
            product, observed["productQuality"] = call(
                entry["caseId"] + "/product-quality",
                lambda: run_cookbook_rule(
                    rule,
                    frame(recipe),
                    equipment_id=recipe["equipmentId"],
                    equipment_kind="chiller",
                    poll_seconds=recipe["pollSeconds"],
                    params_by_rule={rule_id: supplied},
                    weather=None,
                    require_operational_gates=True,
                    apply_quality=True,
                ),
            )
        expected, checks = item["expectedProperty"], []

        def compare(name, actual):
            if name in expected:
                checks.append(
                    {
                        "property": name,
                        "pass": actual == expected[name],
                        "expected": expected[name],
                        "actual": actual,
                    }
                )

        compare("pandasComputeMask", None if compute is None else [bool(v) for v in compute])
        compare("pandasComputeRaisesTypeError", observed["compute"].get("class") == "TypeError")
        compare(
            "pandasPhysicalActiveMask", None if active is None else [bool(v) for v in active[0]]
        )
        compare(
            "directFrameEligibleHoldsSeconds", None if holds is None else [float(v) for v in holds]
        )
        if result is not None:
            res = result[2]
            compare(
                "pandasGatedRawMask",
                None if res.raw_fault is None else [bool(v) for v in res.raw_fault],
            )
            compare(
                "pandasConfirmedMask",
                None if res.confirmed_fault is None else [bool(v) for v in res.confirmed_fault],
            )
        if product is not None:
            compare("productStatus", product.status)
        observed["declaredPropertyChecks"] = checks
        observed["uncomparedProperties"] = [
            name for name in expected if name not in {v["property"] for v in checks}
        ]
        module_custody = {}
        for name, module in tuple(sys.modules.items()):
            if name == "open_fdd" or name.startswith("open_fdd."):
                location = getattr(module, "__file__", None)
                if location is not None:
                    source_path = Path(location).resolve()
                    assert source_path.is_relative_to(expected_root), "Original-package fallback"
                    module_custody[name] = {"path": str(source_path), "sha256": digest(source_path)}
        state["loadedOriginalModules"] = module_custody
        (args.output / (entry["caseId"] + ".json")).write_text(
            json.dumps(observed, indent=2, allow_nan=False) + "\n"
        )
        (args.output / "state.json").write_text(json.dumps(state, indent=2) + "\n")
        if any(not value["pass"] for value in checks):
            raise RuntimeError(
                "FIRST hand/source disagreement preserved; stop without repair/replay: "
                + entry["caseId"]
            )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute-original", action="store_true")
    parser.add_argument("--index", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--installed-package", required=True, type=Path)
    args = parser.parse_args()
    assert args.execute_original, "No oracle execution without the explicit original-only switch"
    args.output.mkdir(parents=True, exist_ok=False)
    execute(args)


if __name__ == "__main__":
    main()
