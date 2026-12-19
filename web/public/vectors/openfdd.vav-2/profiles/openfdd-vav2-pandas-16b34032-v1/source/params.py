"""Resolved VAV-2 catalog parameters and original-phase fingerprint."""

import hashlib
import json
from .band import resolve, apply
from .evidence import json_safe


def resolve_parameters(params_by_rule):
    params = dict(setback_hi=20.0, confirm_min=15.0)
    params.setdefault("require_operational_gate", 0.0)
    overrides = dict(params_by_rule.get("VAV-2", {}))
    legacy = overrides.get("require_operational_gate")
    if "require_run_proof" not in overrides and legacy is not None:
        overrides["require_run_proof"] = legacy
    params.update(overrides)
    for source in params_by_rule.values():
        if isinstance(source, dict) and "occupancy_schedule" in source:
            params.setdefault("occupancy_schedule", source["occupancy_schedule"])
            break
    for source in params_by_rule.values():
        if isinstance(source, dict) and source.get("zone_band") is not None:
            band = resolve(source["zone_band"])
            if band["source"] == "saved":
                params = apply(params, band, explicit=overrides.keys())
            break
    # Preserve the complete reached Source tail, including protected explicit keys.
    if "mix_tol" in overrides:
        for key in (
            "eps_mat",
            "eps_rat",
            "eps_oat",
            "eps_sat",
            "eps_ccet",
            "eps_cclt",
            "eps_hcet",
            "eps_hclt",
        ):
            if key in params and key not in overrides:
                params[key] = float(overrides["mix_tol"])
    if "supply_tol" in overrides and "eps_sat" in params and "eps_sat" not in overrides:
        params["eps_sat"] = float(overrides["supply_tol"])
    aliases = {
        "duct_static_err": "eps_dsp",
        "airflow_err": "eps_airflow",
        "oat_rat_delta_min": "delta_t_min",
        "sat_err": "eps_sat",
        "oa_damper_econ_low": "econ_min_pos",
    }
    for legacy, canonical in aliases.items():
        if legacy in overrides and canonical in params and canonical not in overrides:
            params[canonical] = float(overrides[legacy])
    raw_percent_keys = frozenset(
        {"null_fraction", "always_on_pct", "min_oa_frac", "eps_airflow", "oa_min_margin_pct"}
    )
    # Immutable VAV-2 catalog parameter units: neither is PERCENT. Still visit the tail.
    parameter_units = (("setback_hi", "°C"), ("confirm_min", "min"))
    percent_keys = {key for key, unit in parameter_units if unit == "PERCENT"}
    for key, value in list(params.items()):
        if (
            key in percent_keys
            and key not in raw_percent_keys
            and isinstance(value, (int, float))
            and not isinstance(value, bool)
        ):
            params[key] = float(value) / 100.0
    if "fan_hi" in overrides and "eps_vfd_spd" in params and "eps_vfd_spd" not in overrides:
        fan_hi = float(overrides["fan_hi"])
        if fan_hi > 1.5:
            fan_hi /= 100.0
        params["eps_vfd_spd"] = max(0.0, 1.0 - fan_hi)
    return params


def fingerprint(params, gates_on):
    payload = dict(rule_id="VAV-2", params=json_safe(params), gates=bool(gates_on))
    encoded = json.dumps(payload, sort_keys=True)
    return hashlib.sha1(encoded.encode("utf-8")).hexdigest()[:12]


def confirmation_seconds(params):
    return float(params["confirm_min"]) * 60.0 if "confirm_min" in params else 900


def threshold(params):
    try:
        value = params.get("setback_hi", 20.0)
        value = float(value) if value is not None else float(20.0)
    except (TypeError, ValueError):
        value = float(20.0)
    # Pinned original helper ignores role_units; no new conversion here.
    return float(value)
