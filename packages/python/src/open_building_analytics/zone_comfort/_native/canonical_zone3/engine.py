"""Full canonical zone pipeline: fixed predicates, direct units and seconds."""

import pandas as pd
from ..pandas_zone3_full.engine import normalize_type
from . import gates, kernels, parameters, plots, quality, results, weather
from .catalog import RULES


def evaluate_frame(
    rule_id,
    frame,
    *,
    equipment_id,
    equipment_kind,
    poll_seconds,
    resolved_parameters,
    weather_frame=None,
    site_id="",
    building_id="",
    equipment_type="",
    require_operational_gates=True,
    skip_weather_merge=False,
    apply_quality=True,
):
    rule = RULES[rule_id]
    stamp = equipment_type or str(
        frame.attrs.get("equipment_type") or frame.attrs.get("equipType") or ""
    )
    normalized_type = normalize_type(stamp) or "UNKNOWN"
    site_stamp = str(frame.attrs.get("site_id", ""))
    building_stamp = str(frame.attrs.get("building_id", ""))
    _ = str(frame.attrs.get("equipment_type", normalized_type))
    site, building = site_id or site_stamp, building_id or building_stamp
    base = results.empty(rule_id, equipment_id, site, building, normalized_type)
    if equipment_kind not in rule["kinds"]:
        base.body.update(
            status="NOT_APPLICABLE_EQUIPMENT_TYPE",
            notes=f"NOT_APPLICABLE — rule not applicable to equipment kind '{equipment_kind}'",
        )
        return base
    frame = weather.prepare(frame, weather_frame, skip_weather_merge)
    resolved = resolved_parameters
    fingerprint = parameters.fingerprint(rule_id, resolved)
    missing = [
        role for role in rule["required"] if role not in frame or frame[role].notna().sum() == 0
    ]
    if missing:
        base.body["params_fingerprint"] = fingerprint
        return results.skipped(base, missing)
    delay = resolved["confirm_seconds"]
    base.body["params_fingerprint"] = fingerprint
    # Preserve reachable informational weather checks before quality.
    if weather.DEWPOINT in frame and frame[weather.DEWPOINT].notna().any():
        available = True
    elif weather.TEMPERATURE in frame and weather.HUMIDITY in frame:
        available = (
            frame[weather.TEMPERATURE].notna().any() and frame[weather.HUMIDITY].notna().any()
        )
    else:
        available = False
    del available
    summary, cleaned = quality.assess(frame, rule["required"], rule["optional"])
    coverages = [
        summary["roles"][r]["valid_coverage"] for r in rule["required"] if r in summary["roles"]
    ]
    worst = min(coverages) if coverages else 1.0
    if apply_quality and coverages and worst <= 0.0:
        return results.skipped(
            base,
            [
                r
                for r in rule["required"]
                if r in summary["roles"] and summary["roles"][r]["valid_coverage"] <= 0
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
        if gate.get("gate_source") == "ungated_no_occ" and resolved["require_occupied"]:
            base.body.update(
                status="NOT_ASSESSED_NO_OCCUPANCY",
                fault_hours=0.0,
                notes="NOT_ASSESSED_NO_OCCUPANCY — comfort band requires modeled occupancy_status or a site occupancy schedule.",
            )
            return base
        if rule_id == "openfdd.zone-rh":

            def any_number(role):
                return role in frame and bool(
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
        if worst < resolved["min_valid_coverage"]:
            metrics.update(
                quality_below_minimum=True,
                quality_confidence=min(summary["quality_confidence"], worst),
            )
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
