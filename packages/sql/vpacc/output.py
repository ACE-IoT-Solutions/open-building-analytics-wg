"""Nesting of already computed native fields; no detector or summary arithmetic."""

from .errors import POLICY

VERSION = "oba-vpacc-diagnostics-v1"


def body(rows, totals):
    resets = []
    for row in rows:
        current = []
        if row["clock_reset"] is not None:
            current.append(row["clock_reset"])
        if row["branch_reset"] is not None:
            current.append(row["branch_reset"])
        resets.append(current)
    return {
        "policyId": POLICY,
        "raw": [row["raw"] for row in rows],
        "confirmed": [row["confirmed"] for row in rows],
        "summary": {
            "status": totals["status"],
            "reason": totals["reason"],
            "activeSeconds": totals["active_seconds"],
            "coveredSeconds": totals["covered_seconds"],
            "faultSeconds": totals["fault_seconds"],
        },
        "diagnostics": {
            "diagnosticsVersion": VERSION,
            "error": [row["error_value"] for row in rows],
            "normalizedScore": [row["score"] for row in rows],
            "upperCusum": [row["upper_cusum"] for row in rows],
            "lowerCusum": [row["lower_cusum"] for row in rows],
            "rowReason": [row["row_reason"] for row in rows],
            "resetReasons": resets,
            "occupiedState": [row["occupied_state"] for row in rows],
            "occupiedElapsedMicroseconds": [
                str(row["elapsed_ticks"]) if row["elapsed_ticks"] is not None else None
                for row in rows
            ],
            "upperCrossing": [row["upper_crossing"] for row in rows],
            "lowerCrossing": [row["lower_crossing"] for row in rows],
            "upperPeak": totals["upper_peak"],
            "lowerPeak": totals["lower_peak"],
            "upperCrossingCount": int(totals["upper_crossing_count"]),
            "lowerCrossingCount": int(totals["lower_crossing_count"]),
            "validSampleCount": int(totals["valid_sample_count"]),
            "unknownOccupancySeconds": totals["unknown_seconds"],
        },
    }


def unavailable():
    # Declared structural omission returns before frames or numerical calibration.
    return {
        "policyId": POLICY,
        "raw": [],
        "confirmed": [],
        "summary": {
            "status": "not_applicable",
            "reason": "structural_unavailable",
            "activeSeconds": 0.0,
            "coveredSeconds": 0.0,
            "faultSeconds": 0.0,
        },
        "diagnostics": {
            "diagnosticsVersion": VERSION,
            "error": [],
            "normalizedScore": [],
            "upperCusum": [],
            "lowerCusum": [],
            "rowReason": [],
            "resetReasons": [],
            "occupiedState": [],
            "occupiedElapsedMicroseconds": [],
            "upperCrossing": [],
            "lowerCrossing": [],
            "upperPeak": 0.0,
            "lowerPeak": 0.0,
            "upperCrossingCount": 0,
            "lowerCrossingCount": 0,
            "validSampleCount": 0,
            "unknownOccupancySeconds": 0.0,
        },
    }
