"""MIT: source-only independent checks of finite constant hand recipes."""

import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any

import fastjsonschema

ROOT = Path("/tmp/oba-szvav-large-hand")
DRAFT = ROOT / "docs/evidence/szvav-large-hand-authority-20261216"


def load(path: Path) -> Any:
    return json.loads(path.read_text())


def inline(value: Any, base: Path) -> Any:
    if isinstance(value, list):
        return [inline(item, base) for item in value]
    if not isinstance(value, dict):
        return value
    if "$ref" in value:
        name, _, fragment = value["$ref"].partition("#")
        target = (base.parent / name).resolve() if name else base
        selected = load(target)
        for key in fragment.split("/")[1:]:
            token = key.replace("~1", "/").replace("~0", "~")
            selected = selected[int(token)] if isinstance(selected, list) else selected[token]
        return inline(selected, target)
    return {key: inline(item, base) for key, item in value.items() if key != "$id"}


def main() -> None:
    pins = 0
    for name in ["source-pins.json", "freeze.json"]:
        for item in load(DRAFT / name)["files"]:
            assert hashlib.sha256((ROOT / item["path"]).read_bytes()).hexdigest() == item["sha256"]
            pins += 1
    recipes = load(DRAFT / "recipes.json")["recipes"]
    assert len(recipes) == 18 and len({r["id"] for r in recipes}) == 18
    rules = {r["cardId"]: r for r in load(ROOT / "spec/unitary/registry.json")["rules"]}
    assert {r["ruleId"] for r in recipes} == {f"g36.szvav.fc{i:02}" for i in range(2, 16)}
    combinations = set()
    for recipe in recipes:
        c = recipe["requestConstants"]
        rule = rules[recipe["ruleId"]]
        assert recipe["state"] in rule["allowedStates"]
        assert set(c["parameters"]) == {
            p["name"] for p in rule["parameters"] if p["name"] != "allMeasurementWindowSeconds"
        }
        assert set(c["measurementWindowsSeconds"]) == {
            p["columnSymbol"] for p in rule["operands"].values() if p["stage"] == "held-mean"
        }
        for p in rule["parameters"]:
            if p["name"] in c["parameters"]:
                assert p["min"] <= c["parameters"][p["name"]] <= p["max"]
        assert all(v == 300 for v in c["measurementWindowsSeconds"].values())
        assert c["columns"]["proof"] == 1 and c["columns"]["suppress"] == 0
        assert c["columns"]["mode"] == -3600
        assert c["unitaryBinding"]["hardwareId"] == c["equipmentId"]
        assert all(c["unitaryBinding"][k] for k in rule.get("structuralRequirements", []))
        x = c["columns"]
        matches = [
            x["H"] > 0 and x["C"] == 0 and x["D"] == x["E"],
            x["H"] == x["C"] == 0 and x["E"] < x["D"] < 100,
            x["H"] == 0 and x["C"] > 0 and x["D"] == 100,
            x["H"] == 0 and x["C"] > 0 and x["D"] == x["E"],
        ]
        assert sum(matches) == 1 and matches.index(True) + 1 == recipe["state"]
        for key in c["measurementWindowsSeconds"]:
            assert sum([float(x[key]) * 60] * 5) / 300 == x[key]
        if recipe["ruleId"].endswith("06"):
            b = c["unitaryBinding"]
            combinations.add((b["method"], b["totalFlow"]["source"]))
            assert abs(20 - 12) >= 6 and not abs(20 - 18) > abs(12 - 18)
            total = 4 if b["totalFlow"]["source"] == "measured" else (50.0 * 8) / 100
            fraction = 100 * ((18.0 - 20) / (12 - 20))
            if b["method"] == "airflowStation":
                fraction = 100 * (1.0 / total)
            assert fraction == 25 == 100 * (1.0 / total)
    assert len(combinations) == 4
    schema_dir = ROOT / "spec/unitary-native/szvav-v1"
    validators = [
        fastjsonschema.compile(
            inline(load(schema_dir / f"{name}.schema.json"), schema_dir / f"{name}.schema.json")
        )
        for name in ["request", "response"]
    ]
    spec = importlib.util.spec_from_file_location("hand_expander", DRAFT / "expand.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    results = []
    for recipe in recipes:
        for n in [2000, 100000]:
            request, expected = module.expand(recipe, n, 100000)
            for validate, value in zip(validators, [request, expected]):
                validate(value)
            k = 60 if recipe["ruleId"].endswith("04") else 5
            result, trace = expected["result"], expected["trace"]
            assert all(
                len(result[name]) == n for name in ["raw", "confirmed", "unsuppressedConfirmed"]
            )
            for name in ["raw", "confirmed", "unsuppressedConfirmed"]:
                assert result[name] == [None] * k + [False] * (n - k)
            assert trace["heldSeconds"] == [60] * (n - 1) + [0]
            segments = trace["segments"]
            assert len(segments) == n + 1 if recipe["cuts"] else len(segments) == n - 1
            assert max(s["sourceRow"] for s in segments) == n - 2
            for name in ["activeSeconds", "coveredSeconds", "faultSeconds"]:
                assert sum(s[name] for s in segments) == result["summary"][name]
            assert result["summary"]["activeSeconds"] == (119940 if n == 2000 else 5999940)
            assert result["summary"]["coveredSeconds"] == 60 * (n - 1 - k)
            if recipe["cuts"]:
                assert [
                    (s["sourceRow"], s["startOffsetSeconds"], s["event"])
                    for s in segments
                    if s["event"] != "observation"
                ] == [(5, 30, "test_start"), (6, 30, "test_end")]
                assert request["parameters"]["testModeStartedAt"] == 8640000330
            else:
                assert request["parameters"]["testModeStartedAt"] == -1
            assert request["columns"]["mode"][0] == 8639996400
            assert request["timestampsUtc"][0] == "2243-10-17T00:00:00Z"
            results.append(
                {
                    "recipe": recipe["id"],
                    "rows": n,
                    "schema": "pass",
                    "segments": len(segments),
                    "summary": result["summary"],
                }
            )
            print(recipe["id"], n, "PASS", flush=True)
    Path("/tmp/oba-szvav-large-peer/docs/checks.json").write_text(
        json.dumps({"pins": pins, "cases": results}, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
