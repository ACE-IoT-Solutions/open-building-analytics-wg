"""Typed transport for the isolated Haxall spike; all rule/stage arithmetic is Axon."""

import argparse
import csv
from datetime import datetime
import json
import math
import os
import re
from pathlib import Path
import subprocess
import time
import sys
from typing import Any, Callable

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from packages.axon.harness.metadata import EXTRAS, MEANS, diagnostics  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
ARTIFACTS = ROOT / "packages/axon/build"
REPOSITORY = Path(os.environ.get("OBA_REPOSITORY_ROOT", str(ROOT)))
SOURCES = [
    "generated/bindings",
    "core",
    "pipeline",
    "independent",
    "independent_mean",
    "predicates",
    "fc06",
    "independent_rules",
    "classifier_config",
    "classifier",
    "stage_fixture",
    "fc01",
    "fc04",
    "flatline",
]
RULES = {
    "g36.mzvav.fc01": ("g36.mzvav/fc01", "obaFc01"),
    "g36.mzvav.fc04": ("g36.mzvav/fc04", "obaFc04"),
    "oba.sensor.flatline": ("oba/sensor-flatline", "obaFlatline"),
}
RULES.update(
    {f"g36.mzvav.fc{n:02}": (f"g36.mzvav/fc{n:02}", f"obaFc{n:02}") for n in range(2, 16) if n != 4}
)


def unit_name(unit):
    return {"1": "", "s": "sec"}.get(unit, unit)


def literal(value, unit="") -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False).replace("$", r"\$")
    if isinstance(value, dict):
        return "{" + ", ".join(literal(k) + ": " + literal(v) for k, v in value.items()) + "}"
    if isinstance(value, list):
        return "[" + ", ".join(literal(v) for v in value) + "]"
    if not math.isfinite(value):
        return "null"
    return repr(value) + unit


_DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def csv_number(value):
    """Explicit ASCII decimal CSV transport; never a typed-input text fallback."""
    if isinstance(value, bool):
        return None
    if isinstance(value, str):
        value = value.strip()
        if _DECIMAL.fullmatch(value) is None:
            return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None


def input_rows(path, card):
    required = [r["name"] for r in card["roles"]["required"]]
    units = {r["name"]: unit_name(r["unit"]) for r in card["roles"]["required"]}
    rows = []
    previous = None
    with path.open() as stream:
        reader = csv.DictReader(stream)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)):
            raise ValueError("duplicate CSV columns")
        if not {"timestamp_utc", *required}.issubset(headers):
            raise ValueError("missing required timestamp or role columns")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError("invalid CSV row shape")
            text = row["timestamp_utc"]
            if not text.endswith(("Z", "+00:00")):
                raise ValueError("timestamp must explicitly be UTC")
            fraction = re.search(r"[.,](\d+)(?:Z|\+00:00)$", text)
            if fraction and any(c != "0" for c in fraction.group(1)[3:]):
                raise ValueError("unsupported submillisecond timestamp")
            timestamp = datetime.fromisoformat(text.replace("Z", "+00:00"))
            if previous is not None and timestamp <= previous:
                raise ValueError("timestamps must strictly increase")
            previous = timestamp
            if timestamp.microsecond % 1000:
                raise ValueError("unsupported submillisecond timestamp")
            epoch = datetime(1970, 1, 1, tzinfo=timestamp.tzinfo)
            delta = timestamp - epoch
            millis = delta.days * 86400000 + delta.seconds * 1000 + delta.microseconds // 1000
            cells = ["ts: fromJavaMillis(" + repr(millis) + ', "UTC")']
            for name in required:
                value = csv_number(row[name])
                cells.append(literal(name) + ": " + literal(value, units[name]))
            rows.append("{" + ", ".join(cells) + "}")
    return "obaInputGrid([" + ", ".join(rows) + "], " + literal(required) + ")"


def parameters(card, overrides):
    definitions = {p["name"]: p for p in card["parameters"]}
    if set(overrides) - set(definitions):
        raise ValueError("unknown parameter")
    result: list[str] = []
    for name, definition in definitions.items():
        value = overrides.get(name, definition["default"])
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("parameter must be numeric")
        if not definition["min"] <= value <= definition["max"] or not math.isfinite(value):
            raise ValueError("parameter outside bounds")
        result.append(literal(name) + ": " + literal(value, unit_name(definition["unit"])))
    return "{" + ", ".join(result) + "}"


def config(card):
    roles = card["roles"]["required"]
    result: dict[str, Any] = {
        "roleUnits": {r["name"]: unit_name(r["unit"]) for r in roles},
        "parameterUnits": {p["name"]: unit_name(p["unit"]) for p in card["parameters"]},
        "parameterBounds": {p["name"]: [p["min"], p["max"]] for p in card["parameters"]},
        "allowedValues": {r["name"]: r["allowedValues"] for r in roles if "allowedValues" in r},
    }
    stage = card["pipeline"].get("modeChangeSuppression")
    if stage:
        result["modeRole"] = stage["lastChangedRole"]
    windows = card["pipeline"].get("smoothing", {}).get("windows")
    if windows is not None:
        result["windows"] = [dict(w, diagnostic=MEANS[w["role"]]) for w in windows]
        proof = card["pipeline"]["runProof"]
        result["fanProof"] = {
            "column": proof["statusRole"],
            "source": "status",
            "threshold": proof["threshold"],
        }
        result["stateGate"] = card["pipeline"].get("operatingStateGate")
        result["computedDiagnostics"] = EXTRAS if card["id"] == "g36.mzvav.fc06" else []
    return literal(result)


def parse_output(stdout):
    encoded = stdout.split("OBA_BEGIN\n", 1)[1].split("\nOBA_END", 1)[0]
    return json.loads(encoded)


def execute_script(
    script,
    label="batch",
    library=False,
    repository=None,
    isolated_inputs=False,
    output_error_parser: Callable[[str], Any] | None = None,
):
    from packages.axon.harness.library_guard import verify_image, verify_library

    if library:
        image_id = verify_library(ROOT / "packages/axon", repository, isolated_inputs)["imageId"]
    else:
        image_id = verify_image(ROOT / "packages/axon")["imageId"]
    generated = ARTIFACTS / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    (generated / (label + ".axon")).write_text(script)
    command = [
        "podman",
        "run",
        "--rm",
        "--name",
        "oba-axon-ahus-20261214",
        "--cpus=1",
        "--memory=768m",
        "--memory-swap=768m",
        "--pids-limit=128",
        "--network=none",
        "--read-only",
        "--tmpfs",
        "/tmp:rw,size=128m",
        "--tmpfs",
        "/opt/haxall/temp:rw,size=32m",
        "-v",
        str(ROOT) + ":/work:ro",
        image_id,
        "/work/packages/axon/build/generated/" + label + ".axon",
    ]
    command[-1:] = ["/work/packages/axon/harness/RunLibrary.fan", command[-1]] + (
        [] if library else ["source"]
    )
    image_index = command.index(image_id)
    command[image_index:image_index] = [
        "--workdir",
        "/work/packages/axon",
        "--entrypoint",
        "/opt/haxall/bin/fan",
    ]
    try:
        process = subprocess.run(command, capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired:
        subprocess.run(
            ["podman", "stop", "-t", "1", "oba-axon-ahus-20261214"],
            capture_output=True,
        )
        raise
    (generated / (label + "-stdout.log")).write_text(process.stdout)
    (generated / (label + "-stderr.log")).write_text(process.stderr)
    if library:
        verify_library(ROOT / "packages/axon", repository, isolated_inputs)
    else:
        verify_image(ROOT / "packages/axon")
    if process.returncode:
        if output_error_parser is not None:
            output_error_parser(process.stdout)
        print(process.stdout[-6000:])
        print(process.stderr[-3000:])
        raise RuntimeError("Haxall shell failed: " + str(process.returncode))
    return process.stdout


def magnitude(value):
    return None if value is None else float(value)


def canonical(record):
    rows = record["rows"]
    summary = record["summary"]
    return {
        "raw": [r.get("raw") for r in rows],
        "confirmed": [r.get("confirmed") for r in rows],
        "summary": {
            "status": summary["status"],
            "reason": summary.get("reason"),
            **{
                name: magnitude(summary[name])
                for name in ["activeSeconds", "coveredSeconds", "faultSeconds"]
            },
        },
        "diagnostics": {
            name: [magnitude(r.get(name)) for r in rows] for name in record["diagnosticNames"]
        },
        "timeline": {
            "timestamps": [magnitude(r["epoch"]) for r in record["timeline"]],
            "raw": [r.get("raw") for r in record["timeline"]],
            "confirmed": [r.get("confirmed") for r in record["timeline"]],
        },
    }


def compare(actual, expected, tolerance):
    differences = []
    for name in ["raw", "confirmed"]:
        if actual[name] != expected[name]:
            differences.append(name)
    for name, value in expected["summary"].items():
        found = actual["summary"][name]
        if isinstance(value, (int, float)):
            if abs(found - value) > tolerance:
                differences.append("summary." + name)
        elif found != value:
            differences.append("summary." + name)
    return differences


def run(
    rule_filter="*",
    out=ARTIFACTS / "results.json",
    repository=REPOSITORY,
    library=True,
    isolated_inputs=False,
    selected_rules=None,
):
    import fnmatch

    generated = ARTIFACTS / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    out = Path(out)
    out.unlink(missing_ok=True)
    (generated / "actual.json").unlink(missing_ok=True)
    script = (
        ""
        if library
        else "\n".join((ROOT / "packages/axon/src" / (n + ".axon")).read_text() for n in SOURCES)
    )
    script += "\nresults: []\ngrid: null\n"
    cases = []
    for rule_id, (folder, function) in RULES.items():
        if selected_rules is not None and rule_id not in selected_rules:
            continue
        if not fnmatch.fnmatchcase(rule_id, rule_filter):
            continue
        base = repository / "rules" / folder
        card = json.loads((base / "card.yaml").read_text())
        diagnostic_names = diagnostics(card)
        for path in sorted((base / "vectors").glob("*/case.json")):
            case = json.loads(path.read_text())
            expected = json.loads((path.parent / "expected.json").read_text())
            script += "grid = " + function + "(" + input_rows(path.parent / "input.csv", card)
            script += ", " + parameters(card, case.get("params", {})) + ")\n"
            script += "results = results.add({ruleId: " + literal(rule_id)
            script += ", caseId: " + literal(case["id"]) + ", rows: grid.toRecList"
            script += ', summary: grid.meta["summary"], timeline: grid.meta["timeline"]'
            script += ", diagnosticNames: " + literal(diagnostic_names) + "})\n"
            cases.append((rule_id, case, expected))
    if not cases:
        raise ValueError("No implemented Axon cases matched the rule filter")
    script += 'echo("OBA_BEGIN"); print(results, {json}); echo("OBA_END")\n'
    started = time.perf_counter()
    stdout = execute_script(
        script, library=library, repository=repository, isolated_inputs=isolated_inputs
    )
    elapsed = time.perf_counter() - started
    records = parse_output(stdout)
    actuals = [canonical(r) for r in records]
    results = []
    for (rule_id, case, expected), actual in zip(cases, actuals, strict=True):
        errors = compare(actual, expected, case["tolerance"]["absoluteSeconds"])
        results.append(
            {
                "ruleId": rule_id,
                "caseId": case["id"],
                "pass": not errors,
                "differences": errors,
                "level": 2,
                "implementationVersion": "0.1.0",
                "runtimeVersion": "Haxall4.0.7/Fantom1.0.84.4007",
            }
        )
    out.parent.mkdir(parents=True, exist_ok=True)
    if library:
        from packages.axon.harness.library_guard import verify_library

        verify_library(ROOT / "packages/axon", repository, isolated_inputs)
    out.write_text(
        json.dumps(
            {
                "language": "axon",
                "runtime": "Haxall4.0.7",
                "scope": "isolated spike, not a canonical matrix report",
                "compiledLibrary": library,
                "runtimeSourceRoot": str(ROOT),
                "inputRepository": str(repository.resolve()),
                "sourceMirrorVerified": library and not isolated_inputs,
                "isolatedInputRepository": isolated_inputs,
                "elapsedSeconds": elapsed,
                "results": results,
            },
            indent=2,
        )
        + "\n"
    )
    (generated / "actual.json").write_text(json.dumps(actuals, indent=2) + "\n")
    for result in results:
        if not result["pass"]:
            print(result)
    print("Axon:", sum(r["pass"] for r in results), "/", len(results))
    return all(r["pass"] for r in results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rules", default="*")
    parser.add_argument(
        "--isolated-inputs",
        action="store_true",
        help="Explicit input-only repository mode; never canonical source admission",
    )
    parser.add_argument("--out", type=Path, default=ARTIFACTS / "results.json")
    parser.add_argument("--repository", type=Path, default=REPOSITORY)
    parser.add_argument(
        "--direct-source",
        action="store_true",
        help="Debug source loading instead of the compiled Xeto library",
    )
    args = parser.parse_args()
    raise SystemExit(
        0
        if run(args.rules, args.out, args.repository, not args.direct_source, args.isolated_inputs)
        else 1
    )
