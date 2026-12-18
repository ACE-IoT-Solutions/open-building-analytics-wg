"""Wire nesting only; raw fetched rows/types are independently captured by actor."""

from .constants import PROFILE


def aggregate(prepared, columns, rows):
    if len(rows) != 1 or len(rows[0]) != 4:
        raise RuntimeError("Unexpected utility aggregate SQL shape")
    # These kernels return only0/720 or720*int8 count; conversion is wire packing.
    value = rows[0][1]
    return {
        "profileId": PROFILE,
        "ruleId": prepared["rule"],
        "resultKind": "retrospective-aggregate",
        "scope": {"equipmentId": prepared["scope"], "equipmentKind": prepared["equipmentKind"]},
        "sourceProxy": {
            "value": None if value is None else float(value),
            "unit": "source-fixed-720-proxy",
        },
        "measuredFaultDurationSeconds": None,
        "coveredDurationSeconds": None,
        "faultPercentage": None,
        "severity": None,
    }
