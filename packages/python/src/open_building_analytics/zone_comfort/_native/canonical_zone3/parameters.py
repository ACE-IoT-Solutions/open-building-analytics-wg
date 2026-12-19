"""Literal canonical defaults, direct seconds and independent fingerprint recipe."""

import hashlib
import json
import math
from numbers import Real
from .catalog import COMMON, PROFILE, RULES
from .errors import AdmissionError, pointer
from ..pandas_zone3.band import resolve as resolve_band


def resolve(rule_id, by_rule):
    if by_rule is None:
        by_rule = {}
    if not isinstance(by_rule, dict):
        raise AdmissionError("invalid_configuration", "/parameters")
    overrides = by_rule.get(rule_id, {})
    if not isinstance(overrides, dict):
        raise AdmissionError("invalid_configuration", pointer("parameters", rule_id))
    allowed = set(COMMON) | set(RULES[rule_id]["defaults"]) | {"occupancy_schedule", "zone_band"}
    bad = []
    for name, value in overrides.items():
        if type(name) is not str:
            bad.append("/parameters")
            continue
        where = pointer("parameters", name)
        if name not in allowed:
            bad.append(where)
        elif name in ("require_occupied", "require_operational_gates"):
            if type(value) is not bool:
                bad.append(where)
        elif name not in ("occupancy_schedule", "zone_band"):
            try:
                if (
                    isinstance(value, bool)
                    or not isinstance(value, Real)
                    or not math.isfinite(float(value))
                ):
                    bad.append(where)
            except (OverflowError, ValueError, TypeError):
                bad.append(where)
    if bad:
        raise AdmissionError("invalid_configuration", min(bad))
    result = COMMON | RULES[rule_id]["defaults"] | overrides
    for name in set(COMMON) | set(RULES[rule_id]["defaults"]):
        if name not in ("require_occupied", "require_operational_gates"):
            result[name] = float(result[name])
    # Preserve insertion-order cross-rule schedule/band discovery; do not guess
    # schedule from a data column or silently omit reachable band validation.
    for value in by_rule.values():
        if isinstance(value, dict) and "occupancy_schedule" in value:
            result.setdefault("occupancy_schedule", value["occupancy_schedule"])
            break
    for value in by_rule.values():
        if isinstance(value, dict) and value.get("zone_band") is not None:
            resolve_band(value["zone_band"])
            break
    return result


def fingerprint(rule_id, parameters):
    preimage = json.dumps(
        {"profile": PROFILE, "rule_id": rule_id, "params": parameters},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    )
    return hashlib.sha256(preimage.encode("ascii")).hexdigest()[:12]
