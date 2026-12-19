"""Resolved pandas product parameters, including legacy precedence and spelling."""

import hashlib

from .evidence import safe
from .integers import json_text

DEFAULTS = {
    "SV-RANGE": dict(
        range_scale_temperature=1.0,
        range_scale_humidity=1.0,
        range_scale_pressure=1.0,
        confirm_min=5.0,
        max_silence_hours=0.5,
    ),
    "SV-FLATLINE": dict(
        flatline_tol=0.055556,
        flatline_hours=1.0,
        max_silence_hours=0.5,
        require_operational_gate=1.0,
        confirm_min=5.0,
    ),
    "SV-SPIKE": dict(
        minimum_active_coverage_pct=5.0,
        require_operational_gate=1.0,
        spike_scale=1.0,
        spike_scale_temperature=1.0,
        spike_scale_humidity=1.0,
        spike_scale_pressure=1.0,
        confirm_min=5.0,
        max_silence_hours=0.5,
    ),
    "SV-STALE": dict(stale_after_hours=0.5, confirm_min=0.0),
}


def resolve(rule_id: str, by_rule: dict | None) -> dict:
    all_overrides = by_rule or {}
    parameters = dict(DEFAULTS[rule_id])
    parameters.setdefault("require_operational_gate", 0.0)
    overrides = dict(all_overrides.get(rule_id, {}))
    legacy = overrides.get("require_operational_gate")
    if "require_run_proof" not in overrides and legacy is not None:
        overrides["require_run_proof"] = legacy
    if rule_id != "SV-STALE":
        parameters.setdefault("require_run_proof", 1.0)
    parameters.update(overrides)
    if rule_id == "SV-SPIKE" and "minimum_active_coverage_pct" in overrides:
        value = parameters["minimum_active_coverage_pct"]
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            parameters["minimum_active_coverage_pct"] = float(value) / 100.0
    for source in all_overrides.values():
        if isinstance(source, dict) and "occupancy_schedule" in source:
            parameters.setdefault("occupancy_schedule", source["occupancy_schedule"])
            break
    # Source zone-band application cannot change these four mappings: no comfort
    # pair is a default, and any present pair was explicitly supplied above.
    return parameters


def delay(rule_id: str, parameters: dict) -> float:
    if "confirm_min" in parameters:
        return float(parameters["confirm_min"]) * 60.0
    return 0.0 if rule_id == "SV-STALE" else 300.0


def fingerprint(rule_id: str, parameters: dict, enabled: bool) -> str:
    record = dict(rule_id=rule_id, params=safe(parameters), gates=bool(enabled))
    return hashlib.sha1(json_text(record, sort_keys=True).encode()).hexdigest()[:12]
