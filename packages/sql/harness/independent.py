"""Card-to-relation adapter for handwritten independent SQL rules; evaluation remains SQL."""

import csv
from datetime import datetime, timezone
from pathlib import Path

from packages.sql.harness.classifier_config import csv_number, finite
from packages.sql.harness.stage_transport import execute

SQL = Path(__file__).resolve().parents[1]
RULES = {
    "g36.mzvav.fc02": "fc02",
    "g36.mzvav.fc03": "fc03",
    "g36.mzvav.fc05": "fc05",
    "g36.mzvav.fc06": "fc06",
    "g36.mzvav.fc07": "fc07",
    "g36.mzvav.fc08": "fc08",
    "g36.mzvav.fc09": "fc09",
    "g36.mzvav.fc10": "fc10",
    "g36.mzvav.fc11": "fc11",
    "g36.mzvav.fc12": "fc12",
    "g36.mzvav.fc13": "fc13",
    "g36.mzvav.fc14": "fc14",
    "g36.mzvav.fc15": "fc15",
}
DIAGNOSTICS = {
    "discharge_air_temperature": "averagedSupplyAirTemperature",
    "mixed_air_temperature": "averagedMixedAirTemperature",
    "return_air_temperature": "averagedReturnAirTemperature",
    "outdoor_air_temperature_reference": "averagedOutdoorAirTemperature",
    "cooling_coil_entering_air_temperature_reference": "averagedCoolingCoilEnteringAirTemperatureReference",
    "cooling_coil_leaving_air_temperature_reference": "averagedCoolingCoilLeavingAirTemperatureReference",
    "heating_coil_entering_air_temperature_reference": "averagedHeatingCoilEnteringAirTemperatureReference",
    "heating_coil_leaving_air_temperature_reference": "averagedHeatingCoilLeavingAirTemperatureReference",
}

KERNEL_DIAGNOSTICS = {
    "g36.mzvav.fc06": {
        "temperatureSeparation": "temperature_separation_k",
        "estimatedOutdoorAirFraction": "estimated_outdoor_air_fraction",
        "minimumOutdoorAirFraction": "minimum_outdoor_air_fraction",
        "inputEligibility": "input_eligibility",
    }
}


def load_rows(path, card):
    required = [role["name"] for role in card["roles"]["required"]]
    with Path(path).open() as stream:
        reader = csv.DictReader(stream)
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError("missing required role columns")
        rows = []
        previous = None
        for row in reader:
            stamp = datetime.fromisoformat(row["timestamp_utc"].replace("Z", "+00:00"))
            offset = stamp.utcoffset()
            if offset is None or offset.total_seconds() != 0:
                raise ValueError("timestamp must be UTC")
            if previous is not None and stamp <= previous:
                raise ValueError("timestamps must strictly increase")
            previous = stamp
            rows.append(
                (
                    "equipment",
                    stamp.astimezone(timezone.utc),
                    *(csv_number(row[role]) for role in required),
                )
            )
    return rows


def evaluate(card, rows, overrides, engine="duckdb", dsn=None):
    """Bind card defaults/overrides and raw observations, without control/predicate math."""
    definitions = {item["name"]: item for item in card["parameters"]}
    parameters = {name: item["default"] for name, item in definitions.items()}
    for name, value in overrides.items():
        if name not in definitions:
            raise ValueError(f"unknown parameter: {name}")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or finite(value) is None:
            raise ValueError(f"invalid parameter: {name}")
        if not definitions[name]["min"] <= value <= definitions[name]["max"]:
            raise ValueError(f"parameter out of range: {name}")
        parameters[name] = value
    pipeline = card["pipeline"]
    proof = pipeline["runProof"]
    mode = pipeline["modeChangeSuppression"]
    testing = pipeline["testMode"]
    gate = pipeline.get("operatingStateGate")
    roles = [role["name"] for role in card["roles"]["required"]]
    if any(len(row) != len(roles) + 2 for row in rows):
        raise ValueError("invalid independent input shape")
    times = [row[1].timestamp() for row in rows]
    if any(not a < b for a, b in zip(times, times[1:])):
        raise ValueError("timestamps must strictly increase")
    plan = {
        "config": (
            "status",
            proof["statusRole"],
            proof["threshold"],
            gate["role"] if gate else None,
            gate is not None,
            parameters[pipeline["maxGap"]["secondsParameter"]],
            parameters[pipeline["confirmation"]["secondsParameter"]],
            parameters[pipeline["coverageFloor"]["fractionParameter"]],
        ),
        "controls": (
            True,
            parameters[pipeline["holdoff"]["secondsParameter"]],
            mode["lastChangedRole"],
            parameters[mode["secondsParameter"]],
            parameters[testing["startedAtParameter"]],
            parameters[testing["durationParameter"]],
        ),
        "windows": [
            {"role": item["role"], "seconds": parameters[item["secondsParameter"]]}
            for item in pipeline["smoothing"]["windows"]
        ],
        "required": set(roles),
        "allowed": gate["allowedStates"] if gate else None,
        "kernel": SQL / "rules/g36/mzvav" / f"{RULES[card['id']]}.sql",
        "diagnostics": {
            item["role"]: DIAGNOSTICS[item["role"]] for item in pipeline["smoothing"]["windows"]
        },
        "controlDiagnostics": True,
        "kernelDiagnostics": KERNEL_DIAGNOSTICS.get(card["id"], {}),
        "parameters": parameters,
    }
    columns = {role: [row[index + 2] for row in rows] for index, role in enumerate(roles)}
    return execute(plan, times, columns, engine, dsn)
