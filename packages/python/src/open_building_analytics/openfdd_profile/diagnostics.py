"""Versioned execution evidence from the one native fold; numerical arrays stay numerical."""

import struct
from typing import Any
from ._codec import CodecError, SqlLiteral, seconds_from_microseconds
from .binding import PROFILE_ID, BINDINGS_SHA256
from .frame import History
from .parameters import Parameters
from .trace import TraceRow


def execution_evidence(
    profile: dict[str, Any],
    history: History,
    p: Parameters,
    overrides: dict | None,
    fans: list[bool | None],
    proven: list[bool],
    active: list[bool],
    ready: list[bool] | None,
    holds: list[int],
    derived: dict,
    summary_capture: dict,
) -> tuple[dict, dict]:
    roles = profile["requiredColumns"] + profile["optionalColumns"]
    diagnostics: dict[str, Any] = {
        "wire." + role: [row[role] for row in history.rows] for role in roles
    }
    diagnostics.update(
        ownFanOn=[None if flag is None else float(flag) for flag in fans],
        resolvedRunProof=[float(flag) for flag in proven],
        proofActive=[float(flag) for flag in active],
        rowReady=[None] * len(fans) if ready is None else [float(flag) for flag in ready],
        clockHeldSeconds=[seconds_from_microseconds(value) for value, _ in history.intervals],
        heldSeconds=[seconds_from_microseconds(value) for value in holds],
        **derived,
    )
    coalesced_roles = sorted(
        {key for row in history.rows if isinstance(row, TraceRow) for key in row.operands}
    )
    if not set(coalesced_roles).issubset(profile["coalesceZero"]):
        raise CodecError(
            "invalid_diagnostic_provenance",
            "Captured fallback is not in the immutable source contract",
        )
    provenance = {}
    for role in coalesced_roles:
        values, origins = [], []
        for row in history.rows:
            entry = row.operands.get(role) if isinstance(row, TraceRow) else None
            values.append(None if entry is None else entry[0])
            origins.append("not_evaluated" if entry is None else entry[1])
        diagnostics["effective." + role] = values
        provenance[role] = origins
    parameters = {}
    declared = {meta["wireKey"] for meta in profile["parameters"].values()}
    for key, value in p.wire.items():
        if key not in declared:
            continue
        literal = SqlLiteral.from_float(value)
        parameters[key] = dict(value=value, literalText=literal.text, literalKind=literal.kind)
    explicit = overrides or {}
    fixed_literals = dict(fanProofThreshold=0.05, clockMaxGapSeconds=3600.0)
    if profile["sourceRuleId"] == "FC4":
        fixed_literals.update(
            modeMaxAgeSeconds=3600.0,
            hourBucketSeconds=3600.0,
            coolingStateThreshold=0.1,
            damperStateThreshold=0.5,
            heatingStateThreshold=0.0,
        )
    if profile["coalesceZero"]:
        fixed_literals["sourceCoalesceZero"] = 0.0
    execution = dict(
        version="oba-source-execution-v1",
        profileId=PROFILE_ID,
        adapterId="oba-si-to-openfdd-16b34032-v1",
        sourceCommit="16b34032255f76fc4ff527c094c1b63f6f7085bd",
        registrySha256=BINDINGS_SHA256,
        clockMicroseconds=[str(tick) for tick in history.ticks],
        clockUnixSecondsFloat64Hex=[
            struct.pack(">d", seconds_from_microseconds(tick)).hex() for tick in history.ticks
        ],
        explicitCanonicalOverrideKeys=sorted(explicit),
        explicitWireOverrideKeys=sorted(
            key for key in p.explicit if key != "poll_seconds argument"
        ),
        pollSeconds=p.poll_seconds,
        pollSecondsExplicit="pollSeconds" in explicit,
        wireParameters=parameters,
        confirmationThreshold=dict(
            value=p.effective_confirmation_seconds,
            literalText=p.confirmation.text,
            literalKind=p.confirmation.kind,
        ),
        fixedConstants=p.fixed_constants,
        fixedSourceLiterals=fixed_literals,
        wireInputSeries={role: "wire." + role for role in roles},
        operandProvenance=provenance,
        **summary_capture,
    )
    return diagnostics, execution
