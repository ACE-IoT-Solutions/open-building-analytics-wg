"""Additional native SQL projections and typed transport; no Python FDD evaluator."""

import hashlib
import re
import struct
from .codec import seconds_from_microseconds

POLICY = "postgres-cte-projection-v1"


def array(expression: str, relation: str) -> str:
    return (
        "COALESCE((SELECT jsonb_agg("
        + expression
        + " ORDER BY timestamp_utc) FROM "
        + relation
        + "),'[]'::jsonb)"
    )


def object_sql(fields: dict[str, str]) -> str:
    return (
        "jsonb_build_object("
        + ",".join("'" + key + "'," + value for key, value in fields.items())
        + ")"
    )


def projection(query: str, profile: dict, literals: dict) -> str:
    roles = profile["requiredColumns"] + profile["optionalColumns"]
    wire = {"wire." + role: array('"' + role + '"', "history") for role in roles}
    effective = {
        "effective." + role: array('COALESCE("' + role + '",0)', "history")
        for role in profile["coalesceZero"]
    }
    origins = {
        role: array(
            'CASE WHEN "' + role + "\" IS NULL THEN 'source_fallback' ELSE 'admitted' END",
            "history",
        )
        for role in profile["coalesceZero"]
    }
    running = "fan_on=1"
    if profile["sourceRuleId"] == "FC4":
        running += " AND mode_known=1 AND mode_on=1"
    require = literals["REQUIRE_RUN_PROOF"]
    ordinary = {
        **wire,
        **effective,
        "ownFanOn": array("fan_on", "h"),
        "resolvedRunProof": array(
            f"CASE WHEN {require}<0.5 OR operating_status>0.05 THEN 1 ELSE 0 END", "history"
        ),
        "proofActive": array("proof_active", "final"),
        "rowReady": array("NULL::float8", "final"),
        "clockHeldSeconds": array(
            "CASE WHEN dt_seconds>0 AND dt_seconds<=3600 THEN dt_seconds::float8 ELSE 0::float8 END",
            "ranked",
        ),
        "heldSeconds": array("held_seconds::float8", "final"),
    }
    totals = {
        key: f"trunc({value}*1000000,0)::text"
        for key, value in {
            "unsuppressedCovered": "held",
            "unsuppressedActive": "active",
            "unsuppressedConfirmed": "internal_fault",
            "covered": "covered_seconds",
            "active": "active_seconds",
            "fault": "fault_seconds",
        }.items()
    }
    suppression = {
        "noRunProof": "COALESCE(no_proof=1,TRUE)",
        "insufficientRunningSamples": "CASE WHEN sample_count=0 THEN FALSE ELSE cov_pct<5 END",
        "runningSamples": f"(SELECT COUNT(*) FILTER(WHERE {running}) FROM h)",
        "sampleCount": "sample_count",
        "runningSamplePercent": "cov_pct",
    }
    capture = object_sql(
        {
            "diagnostics": object_sql(ordinary),
            "operandProvenance": object_sql(origins),
            "heldTotalsMicroseconds": object_sql(totals),
            "suppression": object_sql(suppression),
        }
    )
    marker = "  'diagnostics',jsonb_build_object("
    if query.count(marker) != 1:
        raise ValueError("Native projection marker changed")
    return query.replace(marker, "  'nativeCapture'," + capture + ",\n" + marker)


def enrich(
    result: dict,
    profile: dict,
    ticks: list[int],
    values: dict,
    parameter_diagnostics: dict,
    query: str,
    sql_literals: dict,
) -> dict:
    """Split actual SQL arrays/typed evidence, retaining default five-field results unchanged."""
    native = result.pop("nativeCapture")
    diagnostics = {
        key: [None if value is None else float(value) for value in (series or [])]
        for key, series in native["diagnostics"].items()
    }
    diagnostics.update(
        {
            key: [None if value is None else float(value) for value in (series or [])]
            for key, series in result["diagnostics"]["sourceState"].items()
        }
    )
    wire_parameters = {}
    from .source import renderer

    format_value = renderer()._format_value
    for metadata in profile["parameters"].values():
        key = metadata["wireKey"]
        if key == "poll_seconds argument":
            continue
        # The original renderer produced these effective values; no alias hierarchy is reimplemented.
        placeholder = metadata["source"]["sql_placeholder"]
        value = (
            values[placeholder]
            if key != "confirm_min"
            else parameter_diagnostics["wireOverrides"].get(key, metadata["source"]["default"])
        )
        literal = format_value(value)
        wire_parameters[key] = dict(
            value=float(value),
            literalText=literal,
            literalKind="integer" if re.fullmatch(r"-?[0-9]+", literal) else "numeric",
        )
    confirmation = sql_literals["CONFIRM_SECONDS"]
    fixed = dict(fanProofThreshold=0.05, clockMaxGapSeconds=3600.0)
    if profile["sourceRuleId"] == "FC4":
        fixed.update(
            modeMaxAgeSeconds=3600.0,
            hourBucketSeconds=3600.0,
            coolingStateThreshold=0.1,
            damperStateThreshold=0.5,
            heatingStateThreshold=0.0,
        )
    if profile["coalesceZero"]:
        fixed["sourceCoalesceZero"] = 0.0
    legacy = result["diagnostics"]
    result["diagnostics"] = diagnostics
    result["sourceExecution"].update(
        version="oba-source-execution-v1",
        profileId="openfdd-postgres-16b34032-v1",
        adapterId="oba-si-to-openfdd-16b34032-v1",
        sourceCommit="16b34032255f76fc4ff527c094c1b63f6f7085bd",
        registrySha256="98c7a79a737e4007161885124b1c82629a5ae1ab4c02ac950c6cc622222b2bd6",
        clockMicroseconds=[str(tick) for tick in ticks],
        clockUnixSecondsFloat64Hex=[
            struct.pack(">d", seconds_from_microseconds(tick)).hex() for tick in ticks
        ],
        explicitCanonicalOverrideKeys=parameter_diagnostics["explicitCanonicalOverrideKeys"],
        explicitWireOverrideKeys=parameter_diagnostics["explicitWireOverrideKeys"],
        pollSeconds=parameter_diagnostics["pollSeconds"],
        pollSecondsExplicit="pollSeconds" in parameter_diagnostics["explicitCanonicalOverrideKeys"],
        wireParameters=wire_parameters,
        confirmationThreshold=dict(
            value=float(values["CONFIRM_SECONDS"]),
            literalText=confirmation,
            literalKind="integer" if re.fullmatch(r"-?[0-9]+", confirmation) else "numeric",
        ),
        fixedConstants=profile["internalConstants"],
        fixedSourceLiterals=fixed,
        wireInputSeries={
            role: "wire." + role for role in profile["requiredColumns"] + profile["optionalColumns"]
        },
        operandProvenance=native["operandProvenance"],
        suppression=native["suppression"],
        heldTotalsMicroseconds=native["heldTotalsMicroseconds"],
        rowHeldMicroseconds=legacy["heldMicroseconds"],
        engineLocalCapturePolicy=dict(
            id=POLICY,
            coalescedOperands="independent CTE projection; not optimizer short-circuit trace",
            unavailableSeries=["rowReady"],
            operatingState="SQL modes CTE projects all rows; filtered Py/Rust capture may be null on unproven rows",
        ),
        captureProjectionSha256=hashlib.sha256(query.encode()).hexdigest(),
    )
    return result
