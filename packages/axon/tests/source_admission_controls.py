"""Actual compiled normal-transport controls; no FDD expectations or Source capability promotion."""

import json
from pathlib import Path
import tempfile
from packages.axon.harness.source_api import execute_cards
from packages.axon.harness.source_transport import ROOT, PACKAGE, SourceError, csv_input


def main():
    card = json.loads((ROOT / "rules/openfdd/fc1/card.yaml").read_text())
    base = {
        "timestamps": ["2026-01-01T00:00:00.000001Z", "2026-01-01T00:00:00.000002Z"],
        "columns": {
            "discharge_air_static_pressure": [200, 200],
            "discharge_air_static_pressure_setpoint": [250, 250],
            "supply_fan_speed_command": [100, 100],
        },
    }
    checks = []
    with tempfile.TemporaryDirectory(prefix="oba-axon-source-csv-", dir="/tmp") as folder:
        for labels in [("ahu-a", "ahu-b"), ("1", "01"), ("1", "2"), ("", "ahu-b")]:
            path = Path(folder) / "input.csv"
            path.write_text(
                "timestamp_utc,equipment_id,discharge_air_static_pressure,discharge_air_static_pressure_setpoint,supply_fan_speed_command\n2026-01-01T00:00:00.000001Z,"
                + labels[0]
                + ",200,250,100\n2026-01-01T00:00:00.000002Z,"
                + labels[1]
                + ",200,250,100\n"
            )
            try:
                execute_cards([{"card": card, "input": csv_input(path), "params": {}}], ROOT)
            except SourceError as error:
                assert (error.code, error.path) == ("invalid_input", "/columns/equipment_id"), (
                    error.envelope()
                )
            else:
                raise AssertionError("Mixed CSV equipment labels were admitted")
            checks.append("mixed-equipment:" + repr(labels))
    for value in [10**400, -(10**400), True, "2", None]:
        try:
            execute_cards(
                [{"card": card, "input": base, "params": {"confirmationSeconds": value}}], ROOT
            )
        except SourceError as error:
            assert (error.code, error.path) == (
                "invalid_parameter",
                "/params/confirmationSeconds",
            ), error.envelope()
        else:
            raise AssertionError("Invalid override admitted")
        checks.append("typed-parameter:" + str(value))
    output = execute_cards([{"card": card, "input": base, "params": {}}], ROOT)[0]
    assert output[1]["sourceExecution"]["clockMicroseconds"] == [
        "1767225600000001",
        "1767225600000002",
    ]
    assert (
        output[1]["sourceExecution"]["clockUnixSecondsFloat64Hex"][0]
        != output[1]["sourceExecution"]["clockUnixSecondsFloat64Hex"][1]
    )
    receipt = {
        "actualCompiledLibrary": True,
        "normalSourceMirror": True,
        "scope": "Internal transport/native guards; no absent capability bypass or public report claim",
        "negativeControls": len(checks),
        "checks": checks,
        "microsecondClockStringsExact": True,
        "defaultCaptureBothExecuted": True,
    }
    path = PACKAGE / "build/source-admission-controls.json"
    path.write_text(json.dumps(receipt, indent=2) + "\n")
    print(receipt)


if __name__ == "__main__":
    main()
