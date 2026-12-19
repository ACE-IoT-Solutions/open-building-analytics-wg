"""Source parameter order, including reachable otherwise-unused band work."""

import hashlib
import json

from ..pandas_zone3.band import DEADBAND, EPSILON, resolve as resolve_band
from .catalog import RULES
from .evidence_safe import safe


def resolve(rule_id, by_rule):
    all_overrides = by_rule or {}
    result = dict(RULES[rule_id]["defaults"])
    result.update(
        require_operational_gate=1.0, startup_delay_min=0.0, minimum_active_coverage_pct=5.0
    )
    overrides = dict(all_overrides.get(rule_id, {}))
    legacy = overrides.get("require_operational_gate")
    if "require_run_proof" not in overrides and legacy is not None:
        overrides["require_run_proof"] = legacy
    result.update(overrides)
    for source in all_overrides.values():
        if isinstance(source, dict) and "occupancy_schedule" in source:
            result.setdefault("occupancy_schedule", source["occupancy_schedule"])
            break
    for source in all_overrides.values():
        if isinstance(source, dict) and source.get("zone_band") is not None:
            band = resolve_band(source["zone_band"])
            if band["source"] == "saved":
                low, high = float(band["lo_c"]), float(band["hi_c"])
                for lo, hi in (
                    ("zone_t_lo", "zone_t_hi"),
                    ("comfort_low", "comfort_high"),
                    ("zone_lo", "zone_hi"),
                ):
                    if lo not in result or hi not in result:
                        continue
                    if lo not in overrides and hi not in overrides:
                        result[lo], result[hi] = low, high
                    elif lo in overrides and hi not in overrides:
                        if high - float(result[lo]) >= DEADBAND - EPSILON:
                            result[hi] = high
                    elif lo not in overrides and hi in overrides:
                        if float(result[hi]) - low >= DEADBAND - EPSILON:
                            result[lo] = low
            break
    return result


def fingerprint(rule_id, parameters, gates):
    record = {"rule_id": rule_id, "params": safe(parameters), "gates": bool(gates)}
    return hashlib.sha1(json.dumps(record, sort_keys=True).encode("utf-8")).hexdigest()[:12]
