"""Private original hand-stage transport; unchanged APAR fold owns every calculation."""

import json
from pathlib import Path

from packages.axon.harness.apar_conformance import compare
from packages.axon.harness.apar_controls import emit, execute
from packages.axon.harness.apar_metadata import authority
from packages.axon.harness.source_transport import literal

SCOPE = "oba-apar-axon-private-hand-stage-v1"
TIMERS = ("occupancyDelaySeconds", "modeDelaySeconds", "ruleDelaySeconds", "smoothingWeight")


def expand(value):
    """Expand only the original hand packet's literal repetition declarations."""
    if isinstance(value, dict):
        return [value["start"] + index * value["step"] for index in range(value["count"])]
    result = []
    for item in value:
        result.extend([item["value"]] * item["count"] if isinstance(item, dict) else [item])
    return result


def fixture(row: dict, common: dict, threshold: int = 5, number: int = 9) -> dict:
    """No expected data reaches native input; fixture-only allowedModes is explicit."""
    frozen = authority()
    record = next(item for item in frozen["registry"]["rules"] if item["ruleNumber"] == number)
    parameters = {
        item["name"]: item["default"]
        for item in frozen["cards"][f"apar.r{number:02}"]["parameters"]
    }
    supplied = {**common, **row.get("parameters", {})}
    for key in TIMERS:
        if key in supplied:
            parameters[key] = supplied[key]
    if number == 9:
        parameters["temperatureAllowance"] = 0
        record = {**record, "allowedModes": supplied.get("allowedModes", [1])}
    if number == 28 and "maximumTransitionsPerHour" in supplied:
        parameters["maximumTransitionsPerHour"] = supplied["maximumTransitionsPerHour"]
    times, occupied, modes = (expand(row[key]) for key in ("times", "occupied", "mode"))
    columns = {"occupied": occupied, "mode": modes}
    if number == 9:
        columns["outdoor_air_intake_temperature"] = expand(row["temperature"])
        columns["apar_economizer_changeover_temperature"] = [threshold] * len(times)
    return {
        "record": record,
        "parameters": parameters,
        "binding": {
            "occupancyColumn": "occupied",
            "mode": {"kind": "supplied", "column": "mode"},
            "commands": {},
            "tolerances": {"heating": 0.02, "cooling": 0.02, "mixing": 0.02},
        },
        "frame": {"times": times, "columns": columns},
    }


def evaluate(repository: Path, output: Path, identity: str, request: dict) -> dict:
    return execute(
        repository,
        output,
        identity,
        emit(
            'obaAparFold(data["record"],data["parameters"],data["binding"],data["frame"])',
            "data: " + literal(request),
        ),
    )


def check_fields(actual: dict, expected: dict, mean: bool = True) -> list[str]:
    """Compare every declared expected field; no generated scientific expectations."""
    errors = []
    for key, value in expected.items():
        if key == "mean" and mean:
            observed = actual["diagnostics"]["averagedOutdoorAirTemperature"]
        elif key in ("raw", "confirmed", "summary"):
            observed = actual[key]
        elif key in ("activeSeconds", "coveredSeconds", "faultSeconds", "status", "reason"):
            observed = actual["summary"][key]
        else:
            raise ValueError("Unowned expected field: " + key)
        errors.extend(compare(observed, value, "/" + key))
    return errors


def run_hand_stages(repository: Path, output: Path) -> dict:
    """Source-reviewed stage adapter; not public APAR9/card/physical conformance."""
    output.mkdir()
    base = repository / "docs/evidence/apar-intake"
    records = []

    def retain(identity, actual, errors, extra=None):
        (output / identity / "actual-full.json").write_text(json.dumps(actual) + "\n")
        row = {"id": identity, "errors": errors, **(extra or {})}
        records.append(row)
        (output / "progress.json").write_text(json.dumps(records, indent=2) + "\n")
        if errors:
            raise ValueError("FIRST hand-stage mismatch: " + identity + ": " + str(errors[:3]))

    elapsed = {
        row["id"]: row["expected"]
        for row in json.loads(
            (
                repository
                / "docs/evidence/apar-axon-private-source-20261216/literal-elapsed-supplement.json"
            ).read_text()
        )["cases"]
    }
    packet = json.loads((base / "temporal-oracles.json").read_text())
    for row in packet["cases"]:
        actual = evaluate(repository, output, row["id"], fixture(row, packet["parameters"]))
        errors = check_fields(actual, row["expected"])
        for key, expected in elapsed.get(row["id"], {}).items():
            errors.extend(compare(actual["diagnostics"][key], expected, "/" + key))
        retain(row["id"], actual, errors)
    packet = json.loads((base / "default-timing-oracles.json").read_text())
    for row in packet["cases"]:
        actual = evaluate(repository, output, row["id"], fixture(row, packet["parameters"]))
        expected = {
            "raw": expand(row["expectedRaw"]),
            "confirmed": expand(row["expectedConfirmed"]),
            "summary": row["summary"],
        }
        if "expectedMean" in row:
            expected["mean"] = expand(row["expectedMean"])
        retain(row["id"], actual, check_fields(actual, expected))
    packet = json.loads((base / "summary-precedence-oracles.json").read_text())
    for row in packet["cases"]:
        actual = evaluate(repository, output, row["id"], fixture(row, packet["parameters"]))
        retain(
            row["id"],
            actual,
            check_fields(actual, {key: row[key] for key in ("raw", "confirmed", "summary")}),
        )
    row = json.loads(
        (repository / "docs/evidence/apar-s5-supplement/bank-reset-oracle.json").read_text()
    )["case"]
    actual = evaluate(repository, output, row["id"], fixture(row, {}, threshold=80))
    retain(row["id"], actual, check_fields(actual, row["expected"]))
    packet = json.loads((base / "transition-hour-oracles.json").read_text())
    for row in packet["cases"]:
        request = fixture(row, packet["parameters"], number=28)
        actual = evaluate(repository, output, row["id"], request)
        expected = {
            "raw": expand(row["expectedRaw"]),
            "confirmed": expand(row["expectedConfirmed"]),
            "summary": row["summary"],
        }
        errors = check_fields(actual, expected, mean=False)
        unobservable = []
        if "expectedCount" in row:
            counts = expand(row["expectedCount"])
            for index, (observed, value) in enumerate(
                zip(actual["diagnostics"]["transitionCount"], counts, strict=True)
            ):
                if observed is None:
                    unobservable.append(index)
                else:
                    errors.extend(compare(observed, value, f"/transitionCount/{index}"))
        retain(row["id"], actual, errors, {"internalPrewarmupCountNotExposed": unobservable})
    result = {
        "format": SCOPE,
        "records": records,
        "scope": "Private original hand-stage adapter, not APAR9 public conformance; prewarmup internal transition counts remain unobservable, never inferred.",
    }
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def run_transition_witness(repository: Path, output: Path) -> dict:
    """Capture complete original internal counts with the actual production helper."""
    output.mkdir()
    packet = json.loads(
        (repository / "docs/evidence/apar-intake/transition-hour-oracles.json").read_text()
    )
    records = []
    for row in packet["cases"]:
        if "expectedCount" not in row:
            continue  # Original unknown-reset case is owned by the full-fold lane.
        data = {"times": expand(row["times"]), "mode": expand(row["mode"])}
        expression = """do
          changes: []; previousMode: null; counts: []
          data["times"].each((now,index) => do
            mode: data["mode"][index]
            changes = obaAparTransitionStep(changes,previousMode,mode,now)
            previousMode = mode
            counts = counts.add(changes.size)
          end)
          return counts
        end"""
        actual = execute(repository, output, row["id"], emit(expression, "data: " + literal(data)))
        expected = expand(row["expectedCount"])
        errors = compare(actual, expected)
        (output / row["id"] / "actual-counts.json").write_text(json.dumps(actual) + "\n")
        records.append({"id": row["id"], "values": len(actual), "errors": errors})
        (output / "progress.json").write_text(json.dumps(records, indent=2) + "\n")
        if errors:
            raise ValueError("FIRST production transition helper mismatch: " + row["id"])
    result = {
        "format": "oba-apar-axon-private-internal-transition-witness-v1",
        "records": records,
        "scope": "Both complete original62-value expectedCount arrays; unchanged production diagnostics remain null before3600. Surrounding unknown/reset/cadence behavior belongs to the full-fold hand lane.",
    }
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result
