"""Private exact fixed-primary parameter phases, not SQL tuning or SI inference.

Witness16b cookbook parameter registration/__post_init__, runner443–519,
pandas_ref110–126 and data/parity_contract.json. All extra keys/types survive.
"""

import math
from collections.abc import Mapping
from typing import Any

DEFAULTS = {
    "CW-APR-1": {"approach_max": 4.444444, "tower_fan_hi": 95.0, "confirm_min": 15.0},
    "CW-FAN-1": {
        "cw_approach": 3.888889,
        "excess_beyond_approach": 2.777778,
        "tower_fan_hi": 95.0,
        "confirm_min": 15.0,
    },
    "CW-OPT-1": {"cw_approach": 3.888889, "cw_slack": 1.111111, "confirm_min": 15.0},
}


def _stored_zone_number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value) if math.isfinite(value) else None
    if isinstance(value, str) and value.strip():
        try:
            number = float(value)
        except ValueError:
            return None
        return number if math.isfinite(number) else None
    return None


def _visit_stored_zone(raw: Any) -> None:
    # The source resolves this ignored comfort control before fingerprinting.
    # In fixed CW3 defaults no comfort pair exists; any supplied pair's members
    # are BOTH explicit and therefore never rewritten. Preserve conversion/error
    # priority nonetheless (e.g. integer-to-float overflow is not ValueError).
    if not isinstance(raw, Mapping):
        return
    _stored_zone_number(raw.get("lo_c"))
    _stored_zone_number(raw.get("hi_c"))


def resolve(rule: str, parameters: dict | None) -> dict:
    # Fixed original parity adapter injects this float BEFORE caller overrides.
    overrides = {"confirm_min": 15.0, **(parameters or {})}
    result: dict = dict(DEFAULTS[rule])
    result.update(
        require_operational_gate=1.0, startup_delay_min=10.0, minimum_active_coverage_pct=5.0
    )
    legacy = overrides.get("require_operational_gate")
    if "require_run_proof" not in overrides and legacy is not None:
        overrides["require_run_proof"] = legacy
    result["require_run_proof"] = 1.0
    result.update(overrides)
    if overrides.get("zone_band") is not None:
        _visit_stored_zone(overrides["zone_band"])
    # Runtime percent restoration happens even though tower_fan_hi is retired
    # and unused. Registered95 → effective0.95; numeric override1 →0.01.
    if rule != "CW-OPT-1":
        value = result["tower_fan_hi"]
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            result["tower_fan_hi"] = float(value) / 100.0
    return result


def confirmation(parameters: dict) -> float:
    return float(parameters["confirm_min"]) * 60.0
