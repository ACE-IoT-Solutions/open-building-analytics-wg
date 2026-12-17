"""Public shape/binding adapter around the reviewed handwritten source fold."""

from math import isfinite
from typing import Any

from .._chw1_candidate.admission import decode
from .._chw1_candidate.engine import group
from .._chw1_candidate.errors import Chw1Error
from .._chw1_candidate.input import Row as SourceRow
from ..openfdd_profile._codec import CodecError
from .._chw1_candidate.parameters import prepare as parameters
from .binding import closed
from .errors import PROFILE, ChilledWaterError
from .input import prepare


def conversion(value, role, path):
    if value is None:
        return None
    if role in ("supply_chilled_water_temperature", "return_chilled_water_temperature"):
        result = value - 273.15
    elif role == "chilled_water_volume_flow_rate":
        result = value * 1000.0
    elif role == "chiller_electric_power":
        result = value / 1000.0
    else:
        result = value
    if not isfinite(result):
        raise ChilledWaterError("unit_conversion", path, "Unit conversion is not finite.")
    return result


def evaluate(raw: object) -> dict[str, Any]:
    try:
        root = decode(raw)
        admitted = prepare(root)
        selected = closed(
            root["parameterization"],
            ("adapter", "pollSeconds", "overrides"),
            "source_parameters",
            "/parameterization",
        )
        if selected["adapter"] != "source-tuner-v1" or type(selected["adapter"]) is not str:
            raise ChilledWaterError(
                "source_parameters",
                "/parameterization/adapter",
                "Expected explicit source tuner adapter.",
            )
        try:
            params = parameters(
                {
                    "pollSeconds": selected["pollSeconds"],
                    "sourceTunerOverrides": selected["overrides"],
                }
            )
        except Chw1Error as error:
            path = error.path.replace("/sourceTunerOverrides", "/parameterization/overrides", 1)
            if path == "/pollSeconds":
                path = "/parameterization/pollSeconds"
            raise ChilledWaterError(error.code, path, str(error)) from error
        groups = {}
        # Convert only after all admission/tuner checks, in original row/role order.
        for row in admitted.rows:
            cells = {
                role: conversion(value, role, row.paths[role])
                if admitted.units == "canonical-si-v1"
                else value
                for role, value in row.cells.items()
            }
            groups.setdefault(row.source, []).append(SourceRow(row.source, row.tick, cells))
        results = []
        for source, rows in sorted(groups.items(), key=lambda pair: (pair[0] is not None, pair[0])):
            aggregate = group(source, sorted(rows, key=lambda row: row.tick), params)
            results.append(
                {
                    "equipmentId": admitted.bindings[source].hardware,
                    "sourceEquipmentId": source,
                    "aggregate": aggregate,
                }
            )
    except Chw1Error as error:
        if error.code == "source_execution_error" and error.sqlstate == "22003":
            raise ChilledWaterError(
                "source_execution_error", "", "Source float8 subtraction overflow.", "22003"
            ) from error
        raise ChilledWaterError(error.code, error.path, str(error)) from error
    except CodecError as error:
        raise RuntimeError(f"Unsupported CHW codec invariant: {error.code}") from error
    if admitted.batch:
        return {"profileId": PROFILE, "groups": results}
    hardware = next(iter(admitted.bindings.values())).hardware
    return {
        "profileId": PROFILE,
        "equipmentId": hardware,
        "aggregate": results[0]["aggregate"] if results else None,
    }
