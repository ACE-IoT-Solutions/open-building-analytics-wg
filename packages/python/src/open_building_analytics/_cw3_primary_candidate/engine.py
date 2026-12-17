"""Private handwritten fixed-primary CW3 orchestration, no original engine calls.

Witness16b pandas_ref110–126 and runner530–950, restricted by RULE ID rather than
by a narrower frame/dtype/clock domain. Source phase ordering is explicit below.
No public registration, physical qualification, caller descriptor or availability.
"""

from typing import Any

import pandas as pd

from . import (
    context,
    evidence,
    equipment_types,
    oat,
    parameters,
    physical,
    plots,
    predicates,
    quality,
    resolved,
    weather,
)
from .result import Context, RuleResult, adapter_tuple, finalize

FAN_PROOF = (
    "supply_fan_operating_status",
    "fan-speed-feedback",
    "fan-current",
    "fan-power",
    "airflow-proof",
)
COMPRESSOR = (
    "compressor_operating_status",
    "equipment-enable",
    "supply_fan_operating_status",
    "supply_fan_command",
)


def _missing(rule: str, frame: pd.DataFrame) -> list[str]:
    missing = []
    for role in (predicates.WATER, predicates.WETBULB):
        if role not in frame.columns or frame[role].notna().sum() == 0:
            missing.append(role)
    if rule != "CW-OPT-1" and not any(
        role in frame.columns and frame[role].notna().any() for role in predicates.FANS
    ):
        missing.append("cooling_tower_fan_command|cw_fan_cmd|supply_fan_command")
    return missing


def _quality_roles(rule: str, frame: pd.DataFrame) -> list[str]:
    names = [predicates.WATER]
    if rule != "CW-OPT-1":
        names += [
            "cooling_tower_fan_command",
            "cooling_tower_fan_command",
            "supply_fan_command",
            predicates.WETBULB,
        ]
    names += list(FAN_PROOF) + ["supply_fan_command"] + list(physical.PUMP_PROOF)
    names += list(physical.PUMP_COMMAND) + list(COMPRESSOR)
    return [name for name in dict.fromkeys(names) if name in frame.columns]


def _weather_available(frame: pd.DataFrame) -> pd.Series | bool:
    if weather.weather_math.DEW in frame.columns and frame[weather.weather_math.DEW].notna().any():
        return True
    if weather.weather_math.DRY in frame.columns and weather.weather_math.RH in frame.columns:
        return (
            frame[weather.weather_math.DRY].notna().any()
            and frame[weather.weather_math.RH].notna().any()
        )
    return False


def _run(
    rule: str,
    source: pd.DataFrame,
    sidecar: pd.DataFrame | None,
    poll_seconds: float,
    overrides: dict | None,
    equipment: Any,
) -> RuleResult:
    attributes = dict(source.attrs)
    frame = context.rename(source)
    frame.attrs.update(attributes)
    stamped = str(frame.attrs.get("equipment_type") or frame.attrs.get("equipType") or "")
    normalized_type = equipment_types.normalize(stamped) or "UNKNOWN"
    ctx: Context = {
        "site_id": str(frame.attrs.get("site_id", "")),
        "building_id": str(frame.attrs.get("building_id", "")),
        "equipment_type": normalized_type,
    }
    frame = oat.inject(weather.merge(frame, sidecar))
    missing = _missing(rule, frame)
    values = parameters.resolve(rule, overrides)
    if missing:
        return RuleResult(
            rule,
            equipment,
            "SKIPPED_MISSING_ROLES",
            False,
            **ctx,
            missing_roles=missing,
            notes="SKIPPED — missing roles: " + ", ".join(missing),
            params_fingerprint=evidence.fingerprint(rule, values),
        )
    # These source phases are outside its catch: malformed confirmation/quality
    # inputs escape, unlike physical/predicate errors inside the scientific try.
    confirm_seconds = parameters.confirmation(values)
    fingerprint = evidence.fingerprint(rule, values)
    _wx_available = _weather_available(frame)
    assessed = quality.assess(frame, _quality_roles(rule, frame))
    minimum_quality = float(values.get("min_valid_coverage", 0.5))
    required_coverage = [assessed.roles[predicates.WATER].valid_coverage]
    worst = min(required_coverage)
    try:
        active, gate = physical.gate(frame, poll_seconds, values)
        if gate.get("missing_proof") and resolved.enabled(values):
            fallback, source_role = resolved.derive(frame)
            if fallback is not None:
                delay = float(values.get("startup_delay_min", 10.0)) * 60.0
                active = physical.startup(resolved.on(fallback), poll_seconds, delay)
                gate = {
                    **gate,
                    "missing_proof": False,
                    "gate_applied": True,
                    "gate_source": source_role,
                    "startup_delay_seconds": delay,
                    "active_sample_count": int(active.sum()),
                    "active_coverage_pct": round(100.0 * float(active.mean()), 1)
                    if len(active)
                    else 0.0,
                }
        if gate.get("missing_proof"):
            notes = (
                "SKIPPED_MISSING_ROLES — hydronic/plant rule has no pump, flow, "
                "chiller status, current, or power proof"
            )
            return RuleResult(
                rule,
                equipment,
                "SKIPPED_MISSING_ROLES",
                False,
                **ctx,
                missing_roles=["operational-proof"],
                notes=notes,
                params_fingerprint=fingerprint,
            )
        if physical.equipment_off(gate, values):
            notes = (
                f"SKIPPED_EQUIPMENT_OFF — operational gate '{gate.get('gate_kind')}' "
                f"via {gate.get('gate_source')}: no proven-on samples."
            )
            return RuleResult(
                rule,
                equipment,
                "SKIPPED_EQUIPMENT_OFF",
                False,
                **ctx,
                metrics={**gate, **oat.metrics(frame)},
                notes=notes,
                params_fingerprint=fingerprint,
            )
        proof = None
        if resolved.enabled(values):
            series, source_role = resolved.derive(frame)
            if series is None:
                notes = (
                    "SKIPPED (no_run_proof): no status or command of this equipment, "
                    "or of the equipment feeding it, is bound."
                )
                return RuleResult(
                    rule,
                    equipment,
                    "SKIPPED_NO_RUN_PROOF",
                    False,
                    **ctx,
                    missing_roles=["operating_status"],
                    metrics={"skip_reason": "no_run_proof"},
                    notes=notes,
                    params_fingerprint=fingerprint,
                )
            proof = resolved.on(series)
            gate = {**gate, "run_proof_source": source_role}
        raw = predicates.raw(rule, frame, values).reindex(frame.index).fillna(False).astype(bool)
        if proof is not None:
            raw = raw & proof.reindex(frame.index).fillna(False)
        metrics = {**gate, **oat.metrics(frame)}
        metrics["quality"] = assessed.summary()
        metrics["quality_confidence"] = assessed.quality_confidence
        if worst < minimum_quality:
            metrics["quality_below_minimum"] = True
            metrics["quality_confidence"] = min(assessed.quality_confidence, worst)
        if frame.attrs.get("oa_t_injected_from"):
            metrics["oa_t_injected_from"] = frame.attrs["oa_t_injected_from"]
        for attribute, metric in (
            ("mech_oat1_weather_source", "weather_source"),
            ("mech_oat1_proof", "mech_proof"),
            ("hw_oat1_weather_source", "weather_source"),
            ("hw_oat1_proof", "hw_proof"),
            ("econ6_weather_source", "weather_source"),
            ("chw_noload_proof", "mech_proof"),
        ):
            if frame.attrs.get(attribute):
                metrics[metric] = frame.attrs[attribute]
        denominator = proof if proof is not None else pd.Series(True, index=frame.index)
        return finalize(
            rule,
            equipment,
            raw,
            poll_seconds,
            confirm_seconds,
            context=ctx,
            metrics=metrics,
            plot_series=plots.series(frame),
            active_mask=active if bool(gate.get("gate_applied")) else None,
            pct_mask=denominator,
            fingerprint=fingerprint,
        )
    except Exception as error:
        return RuleResult(
            rule,
            equipment,
            "ERROR",
            False,
            **ctx,
            notes=f"ERROR — {type(error).__name__}: {error}",
            params_fingerprint=fingerprint,
        )


def evaluate(
    rule: str,
    frame: pd.DataFrame,
    sidecar: pd.DataFrame | None = None,
    poll_seconds: float = 300.0,
    overrides: dict | None = None,
) -> tuple[float | None, str, RuleResult]:
    if rule not in parameters.DEFAULTS:
        raise KeyError(rule)
    # Preserve the original fixed adapter stamp, including its input-attrs effect.
    frame.attrs["equipment_type"] = "CHILLER"
    supplied = {"confirm_min": 15.0, **(overrides or {})}
    # Original copies the frame before reading the equipment identity argument.
    owned = frame.copy()
    equipment = frame.attrs["equipment_id"]
    result = _run(
        rule, owned, None if sidecar is None else sidecar.copy(), poll_seconds, supplied, equipment
    )
    return adapter_tuple(result, poll_seconds)
