"""Handwritten public scientific orchestration; original Open-FDD is oracle-only."""

from typing import Any, cast

import numpy as np
import pandas as pd

from .._cw3_primary_candidate import physical, predicates, quality, resolved, time
from .._cw3_primary_candidate.engine import _quality_roles
from .._cw3_primary_candidate.result import finalize, adapter_tuple
from . import input as ingress, parameters, weather
from .errors import PROFILE, CondenserWaterError


def frame(ticks: list[int], columns: dict[str, list[float | None]]) -> pd.DataFrame:
    index = pd.to_datetime(np.array(ticks, dtype=np.int64), unit="us", utc=True)
    return pd.DataFrame(
        {role: pd.Series(values, index=index, dtype=float) for role, values in columns.items()},
        index=index,
    )


def assessment(value: quality.FrameQuality) -> dict[str, Any]:
    roles = []
    any_valid: pd.Series | None = None
    for role in value.roles.values():
        flags = role.valid.fillna(False).astype(bool)
        any_valid = flags if any_valid is None else any_valid | flags
        positions = [index for index, on in enumerate(flags) if on]
        roles.append(
            {
                "role": role.role,
                "valid": flags.tolist(),
                "reasons": role.reason_codes.tolist(),
                "good": role.valid_sample_count,
                "bad": role.invalid_sample_count,
                "coverage": role.valid_coverage,
                "reasonCounts": dict(role.reason_counts),
                "first": positions[0] if positions else None,
                "last": positions[-1] if positions else None,
                "confidence": role.quality_confidence,
            }
        )
    positions = [] if any_valid is None else [index for index, on in enumerate(any_valid) if on]
    return {
        "roles": roles,
        "good": value.valid_sample_count,
        "bad": value.invalid_sample_count,
        "coverage": value.valid_coverage,
        "reasonCounts": dict(value.reason_counts),
        "first": positions[0] if positions else None,
        "last": positions[-1] if positions else None,
        "confidence": value.quality_confidence,
    }


def evaluate(selector: str, root: Any) -> dict[str, Any]:
    history = ingress.prepare(root, selector)
    rule = selector.removeprefix("openfdd.").upper()
    poll, values = parameters.prepare(root["parameterization"], rule)
    data = frame(history.ticks, history.columns)
    data.attrs.update(
        {"equipment_id": history.equipment, "run_proof_resolved": history.binding_resolved}
    )
    wx = frame(history.weather_ticks, history.weather)
    # Fix the selected source numeric environment locally, restoring caller policy.
    with np.errstate(divide="warn", over="warn", under="ignore", invalid="warn"):
        return fold(
            selector,
            rule,
            history,
            weather.prepare(data, history.ticks, wx, history.weather_ticks),
            poll,
            values,
        )


def fold(
    selector: str,
    rule: str,
    history: ingress.History,
    data: pd.DataFrame,
    poll: float,
    values: dict[str, Any],
) -> dict[str, Any]:
    holds = time.held_seconds(data.index)
    result: dict[str, Any] = {
        "profileId": PROFILE,
        "ruleId": selector,
        "equipmentId": history.equipment,
        "status": "SKIPPED_MISSING_ROLES",
        "missingRoles": [],
        "timestampUtc": list(history.stamps),
        "raw": None,
        "confirmed": None,
        "physicalActive": None,
        "resolvedProof": None,
        "heldSeconds": [] if holds is None else holds.tolist(),
        "summary": None,
        "quality": None,
        "gate": None,
        "proofSource": None,
        "qualityBelowMinimum": False,
        "qualityConfidence": None,
    }
    missing = [
        role
        for role in (predicates.WATER, predicates.WETBULB)
        if role not in data.columns or not data[role].notna().any()
    ]
    if rule != "CW-OPT-1" and not any(
        role in data.columns and data[role].notna().any() for role in predicates.FANS
    ):
        missing.append("cooling_tower_fan_command|cw_fan_cmd|supply_fan_command")
    if missing:
        result["missingRoles"] = missing
        return result
    confirm_seconds = parameters.source.confirmation(values)
    assessed = quality.assess(data, _quality_roles(rule, data))
    required = resolved.enabled(values)
    try:
        active, gate = physical.gate(data, poll, values)
        if gate.get("missing_proof") and required:
            fallback, source = resolved.derive(data)
            if fallback is not None:
                delay = float(values["startup_delay_min"]) * 60.0
                active = physical.startup(resolved.on(fallback), poll, delay)
                gate = {
                    **gate,
                    "missing_proof": False,
                    "gate_applied": True,
                    "gate_source": source,
                    "startup_delay_seconds": delay,
                    "active_sample_count": int(active.sum()),
                    "active_coverage_pct": round(100.0 * float(active.mean()), 1)
                    if len(active)
                    else 0.0,
                }
    except OverflowError as error:
        # Whitelist the proven source ceil(infinite delay)->int branch only.
        if not np.isfinite(float(values["startup_delay_min"]) * 60.0):
            raise CondenserWaterError(
                "source_execution",
                "/parameterization/overrides",
                "Source physical startup cannot form an infinite row threshold.",
                source_type="OverflowError",
            ) from error
        raise CondenserWaterError(
            "internal_invariant", "", "Unexpected physical numeric error."
        ) from error
    if gate.get("missing_proof"):
        result["missingRoles"] = ["operational-proof"]
        return result
    if gate.get("gate_applied") and (
        int(gate["active_sample_count"]) == 0
        or float(gate["active_coverage_pct"]) < float(values["minimum_active_coverage_pct"])
    ):
        result.update(
            status="SKIPPED_EQUIPMENT_OFF", physicalActive=active.tolist(), gate=gate_wire(gate)
        )
        return result
    proof = None
    if required:
        series, source = resolved.derive(data)
        if series is None:
            result.update(status="SKIPPED_NO_RUN_PROOF", missingRoles=["operating_status"])
            return result
        proof = resolved.on(series)
        gate = {**gate, "run_proof_source": source}
    raw = predicates.raw(rule, data, values).reindex(data.index).fillna(False).astype(bool)
    if proof is not None:
        raw = raw & proof.reindex(data.index).fillna(False)
    denominator = proof if proof is not None else pd.Series(True, index=data.index)
    finished = finalize(
        rule,
        history.equipment,
        raw,
        poll,
        confirm_seconds,
        context={"site_id": "", "building_id": "", "equipment_type": "CHW_PLANT"},
        metrics=gate,
        plot_series={},
        active_mask=active if gate.get("gate_applied") else None,
        pct_mask=denominator,
        fingerprint="",
    )
    hours, _, _ = adapter_tuple(finished, poll)
    below = (
        assessed.roles[predicates.WATER].valid_coverage < float(values["min_valid_coverage"])
        if "min_valid_coverage" in values
        else assessed.roles[predicates.WATER].valid_coverage < 0.5
    )
    confidence = (
        min(assessed.quality_confidence, assessed.roles[predicates.WATER].valid_coverage)
        if below
        else assessed.quality_confidence
    )
    result.update(
        status=finished.status,
        raw=cast(pd.Series, finished.raw_fault).tolist(),
        confirmed=cast(pd.Series, finished.confirmed_fault).tolist(),
        physicalActive=active.tolist(),
        resolvedProof=None if proof is None else proof.tolist(),
        quality=assessment(assessed),
        gate=gate_wire(gate),
        proofSource=gate.get("run_proof_source"),
        qualityBelowMinimum=below,
        qualityConfidence=confidence,
        summary={
            "status": finished.status,
            "tupleFaultHours": hours,
            "displayFaultHours": finished.fault_hours,
            "displayFaultPct": finished.fault_pct,
            "sampleCount": finished.sample_count,
            "faultSampleCount": finished.fault_sample_count,
            "activeSampleCount": finished.metrics["active_sample_count"],
            "totalSampleCount": finished.metrics["total_sample_count"],
            "activeHours": finished.metrics["active_hours"],
            "notes": finished.notes,
        },
    )
    return result


def gate_wire(gate: dict[str, Any]) -> dict[str, Any]:
    return {
        "kind": "hydronic_flow",
        "applied": gate["gate_applied"],
        "source": gate["gate_source"],
        "activeSampleCount": gate["active_sample_count"],
        "activeCoveragePct": gate["active_coverage_pct"],
        "startupSeconds": gate.get("startup_delay_seconds"),
    }
