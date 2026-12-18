"""Explicit installed SQL batch routes; metadata availability precedes caller payloads."""

from . import commissioning, common, frame, metadata, output
from .codec import loads
from .definitions import definition
from .errors import Refusal
from .values import plain_object


def _admission(rule_id, params, binding, lexical):
    floor = common.parameters(params, lexical=lexical)
    binding, hardware, encoding, available = common.common(rule_id, binding)
    if not available:
        return None
    selected = definition(rule_id)
    commissioning.roles(binding, selected)
    calibration = commissioning.calibration(binding, selected, hardware, lexical=lexical)
    return selected, hardware, encoding, calibration, floor


def _evaluate(rule_id, frame_value, params, binding, backend, dsn, lexical):
    prepared = _admission(rule_id, params, binding, lexical)
    if prepared is None:
        return output.unavailable()
    selected, hardware, encoding, calibration, floor = prepared
    ticks, columns = frame.parse(frame_value, selected, hardware, lexical=lexical)
    from . import engine

    with engine.connect(backend, dsn) as connection:
        engine.install(connection, backend)
        rows, totals = engine.run(
            connection,
            backend,
            selected,
            encoding,
            calibration,
            floor,
            ticks,
            columns,
            lexical=lexical,
        )
    return output.body(rows, totals)


def evaluate(rule_id, frame_value, params=None, *, vpacc_binding, profile, dsn=None):
    try:
        backend = metadata.preflight(rule_id, profile)
        return _evaluate(rule_id, frame_value, params, vpacc_binding, backend, dsn, False)
    except Refusal as error:
        return error.envelope()


def evaluate_json(rule_id, raw, *, profile, dsn=None):
    try:
        backend = metadata.preflight(rule_id, profile)
        request = loads(raw)
        if not plain_object(request):
            raise Refusal("invalid_configuration", "")
        if type(request.get("ruleId")) is not str or request["ruleId"] != rule_id:
            raise Refusal("unknown_rule", "/ruleId")
        return _evaluate(
            rule_id,
            request.get("frame"),
            request.get("params"),
            request.get("vpaccBinding"),
            backend,
            dsn,
            True,
        )
    except Refusal as error:
        return error.envelope()


def _csv(rule_id, raw, params, binding, backend, dsn, lexical_binding):
    prepared = _admission(rule_id, params, binding, lexical_binding)
    if prepared is None:
        return output.unavailable()
    selected, hardware, encoding, calibration, floor = prepared
    from . import csv_ingress, engine

    decoded = csv_ingress.decode(raw, selected)
    ticks, columns = frame.parse(decoded, selected, hardware, lexical=True)
    with engine.connect(backend, dsn) as connection:
        engine.install(connection, backend)
        rows, totals = engine.run(
            connection,
            backend,
            selected,
            encoding,
            calibration,
            floor,
            ticks,
            columns,
            lexical=True,
        )
    return output.body(rows, totals)


def evaluate_csv(rule_id, raw, params=None, *, vpacc_binding, profile, dsn=None):
    try:
        backend = metadata.preflight(rule_id, profile)
        return _csv(rule_id, raw, params, vpacc_binding, backend, dsn, False)
    except Refusal as error:
        return error.envelope()
