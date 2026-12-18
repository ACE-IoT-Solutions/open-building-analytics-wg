"""Installed batch API with fixed physical availability before caller access."""

from . import binding, calendar, codec, collectors, current, data, engine, frame
from . import metadata, metrics, parameters, projection
from .errors import Refusal


def _admitted(condition_id, value, overrides, binding_value, backend, dsn, lexical, spec):
    admitted_binding, zone = binding.validate(condition_id, binding_value, lexical)
    supplied, issues = parameters.inputs(spec, admitted_binding, overrides, lexical)
    with engine.connect(backend, dsn) as connection:
        engine.install_primitives(connection, backend)
        engine.install_timers(connection, backend)
        parameters.resolve(connection, backend, supplied, issues)
        rows = frame.validate(value, admitted_binding, lexical)
        labels = data.prepare(
            connection, backend, rows, value["columns"], admitted_binding, spec, lexical
        )
        calendar.prepare(connection, backend, rows, zone, spec["resultKind"] == "local-date")
        if condition_id == "aircx.air.unoccupied-fan-operation":
            calendar.hours(connection)
        current.stage(connection, "timer-factors")
        current.run(connection)
        current.finish(connection)
        collectors.mixing(connection)
        collectors.opened(connection)
        metrics.sensors(connection)
        collectors.selected(connection)
        metrics.windows(connection, condition_id)
        metrics.tracking(connection)
        collectors.daily(connection)
        if spec["resultKind"] == "local-date":
            metrics.daily(connection, condition_id)
        current.stage(connection, "observations")
        current.stage(connection, "pending")
        return projection.output(connection, backend, spec, admitted_binding, len(rows), labels)


def evaluate(condition_id, input_value, parameters=None, *, aircx_binding, backend, dsn=None):
    try:
        spec = metadata.preflight(condition_id, backend)
        return _admitted(
            condition_id, input_value, parameters, aircx_binding, backend, dsn, False, spec
        )
    except Refusal as error:
        return error.envelope()


def evaluate_json(condition_id, raw_request, *, backend, dsn=None):
    try:
        spec = metadata.preflight(condition_id, backend)
        request = codec.loads(raw_request)
        if type(request) is not dict or any(
            key not in ("frame", "parameters", "aircx_binding") for key in request
        ):
            raise Refusal("invalid_shape", "/request")
        return _admitted(
            condition_id,
            request.get("frame"),
            request.get("parameters"),
            request.get("aircx_binding"),
            backend,
            dsn,
            True,
            spec,
        )
    except Refusal as error:
        return error.envelope()
