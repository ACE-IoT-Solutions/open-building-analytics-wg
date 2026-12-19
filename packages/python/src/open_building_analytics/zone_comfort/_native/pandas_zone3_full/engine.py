"""Owned complete zone Source pipeline. Native kernels are internal fixed entries."""

import warnings

import pandas as pd

from ..zone_shared import plots as type_owner, roles, weather
from ..pandas_zone3 import kernels

from . import gates, parameters, plots, quality, results
from .catalog import RULES


def normalize_type(raw):
    if raw is None:
        return ""
    text = str(raw).strip()
    if not text:
        return ""
    key = "".join(char for char in text.upper() if char.isalnum())
    aliases = type_owner.TYPE_ALIASES
    if key in aliases:
        return aliases[key]
    compact = {
        "".join(char for char in alias if char.isalnum()): value for alias, value in aliases.items()
    }
    return compact[key] if key in compact else text.upper()


def renamed(frame):
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("rename_columns expects a DataFrame")
    mapping = {}
    for column in frame.columns:
        key = str(column)
        if (
            key not in roles.CANONICAL
            and key in roles.ALIASES
            and roles.ALIASES[key] not in frame.columns
        ):
            mapping[column] = roles.ALIASES[key]
    if mapping:
        warnings.warn(
            "legacy role columns renamed to canonical roles (removed in 6.0): "
            + ", ".join(
                f"{old} -> {new}" for old, new in sorted(mapping.items(), key=lambda kv: str(kv[0]))
            ),
            DeprecationWarning,
            stacklevel=2,
        )
    return frame.rename(columns=mapping) if mapping else frame


def evaluate_frame(
    rule_id,
    frame,
    *,
    equipment_id,
    equipment_kind,
    poll_seconds,
    params_by_rule=None,
    weather_frame=None,
    site_id="",
    building_id="",
    equipment_type="",
    require_operational_gates=True,
    skip_weather_merge=False,
    apply_quality=True,
):
    rule = RULES[rule_id]
    by_rule = params_by_rule or {}
    attributes = dict(frame.attrs)
    frame = renamed(frame)
    frame.attrs.update(attributes)
    stamp = equipment_type or str(
        frame.attrs.get("equipment_type") or frame.attrs.get("equipType") or ""
    )
    normalized_type = normalize_type(stamp) or "UNKNOWN"
    site_stamp = str(frame.attrs.get("site_id", ""))
    building_stamp = str(frame.attrs.get("building_id", ""))
    # Original _ctx_from_df converts this third field even though the caller
    # discards its returned value. Do not skip its natural errors/side effects.
    _ = str(frame.attrs.get("equipment_type", normalized_type))
    site = site_id or site_stamp
    building = building_id or building_stamp
    base = results.empty(rule_id, equipment_id, site, building, normalized_type)
    if equipment_kind not in rule["kinds"]:
        base.body.update(
            status="NOT_APPLICABLE_EQUIPMENT_TYPE",
            notes=f"NOT_APPLICABLE — rule not applicable to equipment kind '{equipment_kind}'",
        )
        return base
    frame = weather.prepare(frame, weather_frame, skip_weather_merge)
    missing = [
        role
        for role in rule["required"]
        if role not in frame.columns or frame[role].notna().sum() == 0
    ]
    if missing:
        resolved = parameters.resolve(rule_id, by_rule)
        base.body["params_fingerprint"] = parameters.fingerprint(
            rule_id, resolved, require_operational_gates
        )
        return results.skipped(base, missing)
    resolved = parameters.resolve(rule_id, by_rule)
    delay = float(resolved["confirm_min"]) * 60.0 if "confirm_min" in resolved else 900.0
    fingerprint = parameters.fingerprint(rule_id, resolved, require_operational_gates)
    base.body["params_fingerprint"] = fingerprint
    # Weather availability is read before quality in Source even though these
    # three fixed native predicates do not consume the returned boolean.
    if (
        "weather_service_air_dew_point_temperature" in frame
        and frame["weather_service_air_dew_point_temperature"].notna().any()
    ):
        weather_available = True
    elif (
        "weather_service_air_temperature" in frame
        and "weather_service_air_relative_humidity" in frame
    ):
        weather_available = (
            frame["weather_service_air_temperature"].notna().any()
            and frame["weather_service_air_relative_humidity"].notna().any()
        )
    else:
        weather_available = False
    del weather_available
    summary, cleaned = quality.assess(frame, rule["required"], rule["optional"])
    minimum = float(resolved.get("min_valid_coverage", 0.5))
    coverages = [
        summary["roles"][role]["valid_coverage"]
        for role in rule["required"]
        if role in summary["roles"]
    ]
    worst = min(coverages) if coverages else 1.0
    if apply_quality and coverages and worst <= 0.0:
        return results.skipped(
            base,
            [
                role
                for role in rule["required"]
                if role in summary["roles"] and summary["roles"][role]["valid_coverage"] <= 0
            ],
            "SKIPPED — no valid samples after quality normalization",
        )
    if apply_quality:
        frame = frame.assign(**cleaned) if cleaned else frame
    try:
        active, gate = gates.resolve(frame, resolved, poll_seconds, require_operational_gates)
        if gates.off(gate, resolved):
            base.body.update(
                status="SKIPPED_EQUIPMENT_OFF",
                metrics={**gate, **weather.metrics(frame)},
                notes=f"SKIPPED_EQUIPMENT_OFF — operational gate '{gate.get('gate_kind')}' via {gate.get('gate_source')}: no proven-on samples.",
            )
            return base
        if (
            gate.get("gate_source") == "ungated_no_occ"
            and float(resolved.get("require_occupied", 1.0)) >= 0.5
        ):
            base.body.update(
                status="NOT_ASSESSED_NO_OCCUPANCY",
                fault_hours=0.0,
                notes="NOT_ASSESSED_NO_OCCUPANCY — comfort band requires modeled occupancy_status or a site occupancy schedule.",
            )
            return base
        if rule_id == "ZONE-RH":

            def any_number(role):
                return role in frame.columns and bool(
                    pd.to_numeric(frame[role], errors="coerce").notna().any()
                )

            if (
                not any_number("zone_air_relative_humidity")
                and any_number("return_air_relative_humidity")
                and not any_number("supply_fan_operating_status")
                and not any_number("supply_fan_command")
            ):
                return results.skipped(base, ["supply_fan_operating_status|supply_fan_command"])
        raw = getattr(kernels, rule["kernel"])(frame, resolved, poll_seconds)
        raw = raw.reindex(frame.index).fillna(False).astype(bool)
        metrics = {
            **gate,
            **weather.metrics(frame),
            "quality": summary,
            "quality_confidence": summary["quality_confidence"],
        }
        if worst < minimum:
            metrics["quality_below_minimum"] = True
            metrics["quality_confidence"] = min(summary["quality_confidence"], worst)
        if frame.attrs.get("oa_t_injected_from"):
            metrics["oa_t_injected_from"] = frame.attrs["oa_t_injected_from"]
        return results.finalize(
            base,
            raw,
            poll_seconds,
            delay,
            metrics,
            plots.selected(frame, rule["required"]),
            active if gate.get("gate_applied") else None,
        )
    except Exception as error:
        failed = results.empty(rule_id, equipment_id, site, building, normalized_type, fingerprint)
        failed.body.update(status="ERROR", notes=f"ERROR — {type(error).__name__}: {error}")
        return failed
