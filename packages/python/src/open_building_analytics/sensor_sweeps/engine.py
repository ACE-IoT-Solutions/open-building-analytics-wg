"""Handwritten pandas-policy orchestration; no upstream detector dependency."""

from .text import source_text
import json
from typing import Any, cast

import pandas as pd

from . import carrier, evidence, plots, roles, sv_flatline, sv_range, sv_spike, sv_stale, weather
from .context import SweepContext
from .contracts import POLICY, PROFILES, RULES, SourceCallRefusal
from .limits import ALLOWLISTS, DATA, normalize, profiles, scale
from .parameters import delay, fingerprint, resolve
from .quality import assess
from .result import empty, per_role
from .timeline import confirmed_intervals, event_union, value_holds
from .validation import request as validate_request

PROOF = json.loads((DATA / "run_proof.json").read_text())
KINDS = {"ahu", "vav", "chiller", "boiler", "weather", "zone_other", "heatpump"}
SOURCE_ERRORS = (ValueError, TypeError, KeyError, IndexError, OverflowError)


def required(parameters: dict[str, Any], enabled: bool, rule: str) -> bool:
    if not enabled or rule == "SV-STALE":
        return False
    try:
        return (
            float(
                cast(
                    Any,
                    parameters.get(
                        "require_run_proof", parameters.get("require_operational_gate", 1.0)
                    ),
                )
            )
            >= 0.5
        )
    except (TypeError, ValueError):
        return True


def evaluate_frame(rule: str, spec: dict, by_rule: dict, context: dict):
    raw_limits = spec["attributes"].get("sweep_limits")
    limits = normalize(raw_limits) if "sweep_limits" in spec["attributes"] else None
    frame = roles.renamed(carrier.frame(spec, limits))
    kind = spec["equipmentType"] or source_text(
        frame.attrs.get("equipment_type") or frame.attrs.get("equipType") or ""
    )
    kind = plots.equipment_type(kind) or "UNKNOWN"
    result = empty(rule, spec, kind)
    if spec["equipmentKind"] not in KINDS:
        result.body.update(
            status="NOT_APPLICABLE_EQUIPMENT_TYPE",
            notes=f"NOT_APPLICABLE — rule not applicable to equipment kind '{spec['equipmentKind']}'",
        )
        return result
    sidecar = (
        carrier.frame(
            spec["weather"],
            normalize(spec["weather"]["attributes"]["sweep_limits"])
            if spec["weather"] is not None and "sweep_limits" in spec["weather"]["attributes"]
            else None,
        )
        if spec["weather"] is not None
        else None
    )
    frame = weather.prepare(frame, sidecar, context["skip_weather_merge"])
    explicit = isinstance(frame.attrs.get("sweep_units"), dict)
    raw_units = frame.attrs["sweep_units"] if explicit else frame.attrs.get("role_units")
    units = (
        {source_text(key): source_text(value) for key, value in raw_units.items() if value}
        if isinstance(raw_units, dict)
        else {}
    )
    column_map = frame.attrs.get("column_map")
    column_units = column_map.get("units") if isinstance(column_map, dict) else None
    if isinstance(column_units, dict):
        units.update(
            {
                source_text(key): source_text(value)
                for key, value in column_units.items()
                if value and (not explicit or source_text(key) in frame.attrs["sweep_units"])
            }
        )
    if units or explicit:
        frame.attrs["units_map"] = units
    parameters = resolve(rule, by_rule)
    missing = not any(
        role in frame and frame[role].notna().any() for role in ALLOWLISTS["SV-RANGE"]
    )
    if missing:
        result.body.update(
            status="SKIPPED_MISSING_ROLES",
            missing_roles=["any sensor role from sweep list"],
            notes="SKIPPED — missing roles: any sensor role from sweep list",
            params_fingerprint=fingerprint(rule, parameters, context["require_operational_gates"]),
        )
        return result
    try:
        confirmation = delay(rule, parameters)
    except (ValueError, TypeError, OverflowError) as error:
        raise SourceCallRefusal(error) from error
    result.body["params_fingerprint"] = fingerprint(
        rule, parameters, context["require_operational_gates"]
    )
    # Preserve the source's early conversion even though sweeps have no required-role coverage.
    try:
        float(parameters.get("min_valid_coverage", 0.5))
    except (ValueError, TypeError, OverflowError) as error:
        raise SourceCallRefusal(error) from error
    quality, cleaned = assess(frame)
    if context["apply_quality"]:
        for role in ALLOWLISTS["SV-RANGE"]:
            if role in cleaned and role in frame:
                cleaned[role] = frame[role]
        frame = cleaned
    try:
        active_required = bool(int(float(parameters.get("require_operational_gate", 0))))
        metrics: dict[str, Any] = dict(
            gate_kind="always",
            gate_applied=False,
            gate_source="disabled"
            if not context["require_operational_gates"] or not active_required
            else "always",
            active_sample_count=len(frame),
            active_coverage_pct=100.0,
        )
        proof_ok = None
        if required(parameters, context["require_operational_gates"], rule):
            proof, source = roles.proof(frame, PROOF["own"])
            if proof is None:
                result.body.update(
                    status="SKIPPED_NO_RUN_PROOF",
                    missing_roles=["operating_status"],
                    metrics={"skip_reason": "no_run_proof"},
                    notes="SKIPPED (no_run_proof): no status or command of this equipment, or of the equipment feeding it, is bound.",
                )
                return result
            proof_ok = proof.fillna(0).gt(PROOF["threshold"])
            metrics["run_proof_source"] = source
        if not context["require_operational_gates"]:
            parameters = {**parameters, "require_run_proof": 0}
        gate = roles.proof_mask(frame, parameters, PROOF["own"], PROOF["threshold"])
        tolerance = 0.055556
        try:
            tolerance = float(parameters.get("flatline_tol", tolerance))
        except (TypeError, ValueError):
            pass
        resolved = profiles(frame, rule, tolerance)
        computation = SweepContext(
            frame,
            parameters,
            carrier.scalar(spec["pollSeconds"]),
            tuple(ALLOWLISTS[rule]),
            resolved,
            gate,
            lambda role, kind: scale(parameters, role, kind),
        )
        if rule == "SV-STALE":
            segments = sv_stale.intervals(computation)
        else:
            compute = {
                "SV-RANGE": sv_range.masks,
                "SV-FLATLINE": sv_flatline.masks,
                "SV-SPIKE": sv_spike.masks,
            }[rule]
            masks = compute(computation)
            segments = {
                role: value_holds(
                    frame,
                    cast(pd.Series, frame[role]),
                    mask,
                    computation.poll,
                    computation.number("max_silence_hours", 0.5),
                )
                for role, mask in masks.items()
            }
        raw = event_union(frame.index, segments).reindex(frame.index).fillna(False).astype(bool)
        generic = evidence.confirm(raw, computation.poll, confirmation)
        generic_hours = evidence.hours(generic, computation.poll)
        denominator = (
            proof_ok.reindex(raw.index).fillna(False).astype(bool)
            if proof_ok is not None
            else pd.Series(True, index=raw.index)
        )
        active_hours = evidence.hours(denominator, computation.poll)
        percentage = 100.0 * generic_hours / active_hours if active_hours else 0.0
        metrics.update(weather.metrics(frame))
        metrics.update(
            quality=quality,
            quality_confidence=quality["quality_confidence"],
            sensors_checked=[role for role in ALLOWLISTS["SV-RANGE"] if role in frame],
        )
        raw, confirmed, role_masks, statistics = confirmed_intervals(
            frame.index, segments, confirmation
        )
        metrics["sv_sweep_evidence"] = [
            per_role(frame, role, role_masks[role], statistics[role]) for role in segments
        ]
        metrics["sv_sweep_confirmed_roles"] = {
            role: mask.astype(int) for role, mask in role_masks.items()
        }
        if rule != "SV-STALE":
            metrics["active_hours"] = round(active_hours, 6)
        metrics.setdefault("total_sample_count", len(frame))
        hours = max((record["fault_hours"] for record in statistics.values()), default=0.0)
        count = int(confirmed.sum())
        if frame.attrs.get("oa_t_injected_from"):
            metrics["oa_t_injected_from"] = frame.attrs["oa_t_injected_from"]
        for attr, name in [
            ("mech_oat1_weather_source", "weather_source"),
            ("mech_oat1_proof", "mech_proof"),
            ("hw_oat1_weather_source", "weather_source"),
            ("hw_oat1_proof", "hw_proof"),
            ("econ6_weather_source", "weather_source"),
            ("chw_noload_proof", "mech_proof"),
        ]:
            if frame.attrs.get(attr):
                metrics[name] = frame.attrs[attr]
        result.body.update(
            applicable=True,
            status="FAULT" if count else "PASS",
            fault_hours=float(hours),
            fault_pct=round(percentage, 2),
            sample_count=len(frame),
            fault_sample_count=count,
            metrics=metrics,
            notes=f"{hours:.1f}h fault" if count else "No confirmed faults",
        )
        result.raw, result.confirmed, result.plots = raw, confirmed, plots.selected(frame)
        return result
    except SOURCE_ERRORS as error:
        result = empty(rule, spec, kind, result.body["params_fingerprint"])
        result.body.update(
            status="ERROR", applicable=False, notes=f"ERROR — {type(error).__name__}: {error}"
        )
        return result


def refusal(profile: str, error: Exception, phase: str) -> dict:
    return dict(
        profileId=profile,
        policyId=POLICY,
        sourceRefusal=dict(
            sourceType=type(error).__module__ + "." + type(error).__name__,
            phase=phase,
            message=str(error),
        ),
    )


def evaluate_request(selected: str, document: dict) -> dict:
    document = validate_request(selected, document)
    results = []
    for frame in document["frames"]:
        try:
            native = evaluate_frame(
                RULES[selected], frame, document["paramsByRule"], document["context"]
            )
        except SourceCallRefusal as outcome:
            return refusal(PROFILES[selected], outcome.source_error, "original-call")
        try:
            wire = native.wire(frame["index"])
        except ValueError as error:
            return refusal(PROFILES[selected], error, "original-result-projection")
        results.append(wire)
    return dict(profileId=PROFILES[selected], policyId=POLICY, results=results)
