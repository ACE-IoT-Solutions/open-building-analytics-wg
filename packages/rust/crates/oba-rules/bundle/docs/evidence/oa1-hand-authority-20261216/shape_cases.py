"""Explicit structural/oracle controls; original refusal names, no invented native wire."""

from common import case

CASES = []
for role in [
    "mixed_air_temperature",
    "return_air_temperature",
    "outdoor_air_intake_temperature",
    "supply_fan_operating_status",
    "outdoor_air_intake_minimum",
]:
    c = case(
        "missing-column-" + role,
        "missing",
        0,
        "Literal SQL-column omission is not an allNULL column; original SELECT must fail undefined_column.",
        omit=[role],
    )
    c["sqlError"] = "42703"
    CASES.append(c)
for id, params, message in [
    ("retired-startup-control", {"startup_delay_min": 0}, "was retired"),
    ("retired-coverage-control", {"minimum_active_coverage_pct": 0}, "was retired"),
    ("registry-name-not-renderer-key", {"confirm_seconds": 0}, "Unknown tuner"),
    ("confirm-rows-is-not-a-control", {"confirm_rows": 1}, "Unknown tuner"),
    ("minimum-control-outside-range", {"min_oa_frac": 0}, "outside"),
    ("boolean-control-kind", {"require_run_proof": True}, "must be a finite number"),
]:
    c = case(
        id,
        "boundary",
        0,
        "Pinned renderer refuses this new override before SQL; no candidate error invented.",
        params=params,
    )
    c["rendererError"] = dict(type="ValueError", messageContains=message)
    CASES.append(c)

multi = case(
    "equipment-isolation",
    "fault",
    900,
    "SeparateAHUs: A defaultfault900/1800; B fraction20 has0/1800. No crosspartition mixing.",
)
multi["equipment"] = [
    dict(id="OA-A", values={}),
    dict(id="OA-B", values={"mixed_air_temperature": 16}, faultSeconds=0),
]
CASES.append(multi)
utc = case(
    "explicit-offset-equivalent",
    "boundary",
    900,
    "First01:00+01:00 equals00:00Z; TIMESTAMPTZ preserves300secondholds.",
)
utc["firstTimestamp"] = "2020-01-01T01:00:00+01:00"
CASES.append(utc)
