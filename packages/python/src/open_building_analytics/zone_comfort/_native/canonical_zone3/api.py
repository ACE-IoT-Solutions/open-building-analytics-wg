"""Explicit native frame APIs; Source compatibility remains a separate entry."""

from .catalog import RULES
from .errors import AdmissionError


def evaluate_frame(
    rule_id,
    frame,
    *,
    binding,
    params_by_rule=None,
    weather_frame=None,
    weather_binding=None,
    equipment_id,
    equipment_kind,
    poll_seconds,
    site_id="",
    building_id="",
    equipment_type="",
    require_operational_gates=True,
    skip_weather_merge=False,
    apply_quality=True,
):
    # Low-level handwritten native API. Production wrapper must authenticate
    # physical card/custody before reaching this function; no caller-supplied
    # availability flag or executable predicate is accepted here.
    if type(rule_id) is not str or rule_id not in RULES:
        return {"error": {"code": "unknown_rule", "path": "/ruleId"}}
    from . import admission
    from . import binding as binding_owner
    from . import engine, numeric

    try:
        bindings, resolved, poll_seconds = admission.resolve(
            rule_id,
            binding,
            params_by_rule,
            weather_binding,
            weather_frame is not None,
            poll_seconds,
            dict(
                require_operational_gates=require_operational_gates,
                skip_weather_merge=skip_weather_merge,
                apply_quality=apply_quality,
            ),
        )
        bound, carriers = binding_owner.apply(frame, bindings)
        prepared = numeric.prepare(bound, carriers)
        weather = None
        if weather_frame is not None:
            if weather_binding is None:
                raise AdmissionError("invalid_configuration", "/weatherBinding")
            bound, carriers = binding_owner.apply(weather_frame, weather_binding)
            weather = numeric.prepare(bound, carriers)
    except AdmissionError as error:
        return error.envelope()
    from .source_result import logical19

    result = engine.evaluate_frame(
        rule_id,
        prepared,
        equipment_id=equipment_id,
        equipment_kind=equipment_kind,
        poll_seconds=poll_seconds,
        resolved_parameters=resolved,
        weather_frame=weather,
        site_id=site_id,
        building_id=building_id,
        equipment_type=equipment_type,
        require_operational_gates=require_operational_gates,
        skip_weather_merge=skip_weather_merge,
        apply_quality=apply_quality,
    )
    return logical19(result)


def evaluate_source_frame(rule_id, frame, **kwargs):
    # Source profile keeps original rule IDs, arguments, return type and natural
    # errors. No canonical binding/quality/unit/transport policy is inserted.
    from ..pandas_zone3_full.engine import evaluate_frame as source_evaluate

    return source_evaluate(rule_id, frame, **kwargs)
