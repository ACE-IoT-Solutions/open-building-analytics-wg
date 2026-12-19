"""Handwritten complete reached VAV-2 Source pipeline; caught region is explicit."""

from typing import Any
import pandas as pd
from .context import identities
from .params import resolve_parameters, confirmation_seconds, fingerprint, threshold
from .quality import assess_frame, apply_normalized
from .quality_data import FAN_PROOF, FAN_COMMAND, PUMP_PROOF, PUMP_COMMAND, COMPRESSOR
from .plots import select
from .result import skipped, not_applicable, error_result, finalize
from .vocabulary import rename_columns

REQUIRED = ("zone_air_temperature", "occupancy_status")
KINDS = ("vav", "zone_other", "heatpump", "baseboard")
UNOCUPIED = {"unoccupied", "unocc", "off", "false", "night", "standby", "setback", "no"}


def unoccupied(frame):
    column = next(
        (name for name in ("occupancy_status", "occ_mode", "occ-mode") if name in frame.columns),
        None,
    )
    if column is None:
        return pd.Series(False, index=frame.index)
    raw = frame[column]
    labels = raw.astype(str).str.strip().str.lower().isin(UNOCUPIED)
    numeric = pd.to_numeric(raw, errors="coerce")
    return labels | (numeric.notna() & (numeric <= 0.05))


def operational_mask(frame: Any, params, enabled) -> Any:
    # VAV-2's actual GateSpec is always. The conversion still occurs before its return.
    meta = dict(
        gate_kind="always",
        gate_applied=False,
        gate_source="always",
        active_sample_count=int(len(frame)),
        active_coverage_pct=100.0,
    )
    require = bool(int(float(params.get("require_operational_gate", 0))))
    if not enabled or meta["gate_kind"] == "always" or not require:
        active = pd.Series(True, index=frame.index)
        meta["gate_source"] = "disabled" if not enabled or not require else "always"
        return active, meta


def run_proof_gate_on(params, gates_on):
    # Original checks caller truth before fixed VAV-2 catalog exemption. No proof math.
    if not gates_on:
        return False
    return False


def evaluate_frame(
    frame,
    *,
    equipment_id,
    equipment_kind,
    poll_seconds,
    params_by_rule=None,
    weather=None,
    site_id="",
    building_id="",
    equipment_type="",
    require_operational_gates=True,
    skip_weather_merge=False,
    apply_quality=True,
):
    params_by_rule = params_by_rule or {}
    attrs = dict(frame.attrs)
    frame = rename_columns(frame, warn=True)
    frame.attrs.update(attrs)
    identity = identities(frame, equipment_type, site_id, building_id)
    if KINDS and equipment_kind not in KINDS:
        return not_applicable(equipment_id, equipment_kind, **identity)
    # The parameter weather intentionally has the original API name; use a local module alias.
    from . import weather as weather_owner

    effective = (
        frame if skip_weather_merge else weather_owner.inject(weather_owner.merge(frame, weather))
    )
    missing = [
        role
        for role in REQUIRED
        if role not in effective.columns or effective[role].notna().sum() == 0
    ]
    if missing:
        pre_params = resolve_parameters(params_by_rule)
        return skipped(
            equipment_id,
            missing,
            params_fingerprint=fingerprint(pre_params, require_operational_gates),
            **identity,
        )
    params = resolve_parameters(params_by_rule)
    confirm_seconds = confirmation_seconds(params)
    fp = fingerprint(params, require_operational_gates)
    wx_ok = weather_owner.available(effective)
    # Weather availability is reached even though this predicate does not use its value.
    _ = wx_ok
    quality_roles = list(dict.fromkeys([*REQUIRED, "occupancy_status"]))
    quality_roles.extend(FAN_PROOF)
    quality_roles.extend(FAN_COMMAND)
    quality_roles.extend(PUMP_PROOF)
    quality_roles.extend(PUMP_COMMAND)
    quality_roles.extend(COMPRESSOR)
    quality_roles = list(dict.fromkeys(quality_roles))
    quality = assess_frame(effective, [role for role in quality_roles if role in effective.columns])
    minimum = float(params.get("min_valid_coverage", 0.5))
    coverages = [quality.roles[role].valid_coverage for role in REQUIRED if role in quality.roles]
    worst = min(coverages) if coverages else 1.0
    if apply_quality and coverages and worst <= 0.0:
        return skipped(
            equipment_id,
            [
                role
                for role in REQUIRED
                if role in quality.roles and quality.roles[role].valid_coverage <= 0
            ],
            notes="SKIPPED — no valid samples after quality normalization",
            params_fingerprint=fp,
            **identity,
        )
    if apply_quality:
        effective = apply_normalized(effective, quality, attach_raw_and_flags=False)
    try:
        active, gate = operational_mask(effective, params, require_operational_gates)
        # The fixed exempt result is False, but the reached caller truth visit remains.
        run_proof_gate_on(params, require_operational_gates)
        limit = threshold(params)
        temperature = pd.to_numeric(effective["zone_air_temperature"], errors="coerce")
        raw = temperature.notna() & unoccupied(effective) & (temperature > limit)
        raw = raw.reindex(effective.index).fillna(False).astype(bool)
        metrics = {**dict(gate), **weather_owner.metrics(effective)}
        metrics["quality"] = quality.summary()
        metrics["quality_confidence"] = quality.quality_confidence
        if worst < minimum:
            metrics["quality_below_minimum"] = True
            metrics["quality_confidence"] = min(quality.quality_confidence, worst)
        if effective.attrs.get("oa_t_injected_from"):
            metrics["oa_t_injected_from"] = effective.attrs["oa_t_injected_from"]
        for source, destination in (
            ("mech_oat1_weather_source", "weather_source"),
            ("mech_oat1_proof", "mech_proof"),
            ("hw_oat1_weather_source", "weather_source"),
            ("hw_oat1_proof", "hw_proof"),
            ("econ6_weather_source", "weather_source"),
            ("chw_noload_proof", "mech_proof"),
        ):
            if effective.attrs.get(source):
                metrics[destination] = effective.attrs[source]
        return finalize(
            equipment_id,
            raw,
            poll_seconds,
            confirm_seconds,
            metrics=metrics,
            plot_series=select(effective),
            active_mask=active if bool(gate.get("gate_applied")) else None,
            params_fingerprint=fp,
            **identity,
        )
    except Exception as error:
        return error_result(equipment_id, error, params_fingerprint=fp, **identity)
