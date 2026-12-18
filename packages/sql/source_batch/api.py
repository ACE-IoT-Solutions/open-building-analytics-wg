"""Installed retrospective two-ABI entry points; no detector/Source oracle imports."""

from ..source_transport.json_values import TransportError, load
from . import metadata


def _error(error):
    result = {"code": error.code}
    if getattr(error, "path", "") or not hasattr(error, "sqlstate"):
        result["path"] = error.path
    if hasattr(error, "sqlstate"):
        result["sqlstate"] = error.sqlstate
    return {"error": result}


def _reset(selected, request, backend, dsn, lexical):
    from ..reset_trim.admission import AdmissionError, admit, selected as request_rule
    from ..reset_trim.engine import SourceExecutionError, definitions, run
    from ..reset_trim.parameters import ParameterError

    try:
        rule = request_rule(request)
        if selected != "openfdd." + rule.lower():
            raise AdmissionError("rule", "/rule_id")
        rule, chosen, rows = admit(request, definitions(), lexical=lexical)
        return run(rule, chosen, rows, backend, dsn)
    except (AdmissionError, ParameterError, SourceExecutionError) as error:
        return _error(error)


def _economizer(selected, request, backend, dsn, lexical):
    from ..economizer.binding import BindingError, admit
    from ..economizer.engine import SourceExecutionError, definitions, run
    from ..economizer.frames import FrameError, history, weather
    from ..economizer.parameters import ParameterError, parameters

    try:
        if type(request) is not dict:
            raise FrameError("invalid_input", "/input")
        if type(request.get("ruleId")) is not str or request["ruleId"] != selected:
            raise FrameError("unknown_rule", "/ruleId")
        config = definitions()[selected]
        controls = {p["name"]: p for p in config["parameters"]}
        chosen = parameters(request.get("params"), controls, lexical=lexical)
        raw_weather = request.get("weather")
        bound = admit(
            int(selected.rsplit("-", 1)[1]), config, request.get("economizerBinding"), raw_weather
        )
        from ..source_transport import diagnostics

        if diagnostics._STREAM is not None:
            diagnostics.event("economizer-qualified-binding", request.get("economizerBinding"))
        frame = history(request.get("frame"), bound, config, lexical=lexical)
        sidecar = weather(raw_weather, lexical=lexical)
        return run(
            selected,
            chosen,
            frame.ticks,
            frame.columns,
            sidecar.ticks,
            sidecar.columns,
            backend,
            dsn,
        )
    except (BindingError, FrameError, ParameterError, SourceExecutionError) as error:
        return _error(error)


def evaluate(selected, request, *, backend, dsn=None, streaming=False):
    """Plain containers stay plain; typed strings never serialize through JSON coercion."""
    return _evaluate(selected, request, backend, dsn, streaming, lexical=False)


def evaluate_json(selected, payload, *, backend, dsn=None, streaming=False):
    """Whole raw payload is decoded only after selected availability and physical gates."""
    return _evaluate(selected, payload, backend, dsn, streaming, lexical=True)


def _evaluate(selected, value, backend, dsn, streaming, lexical):
    try:
        metadata.preflight(selected, backend)
        if streaming is not False:
            raise metadata.Refusal("batch_only", "/ruleId")
        if lexical:
            try:
                value = load(value)
            except TransportError as error:
                econ = selected.startswith("openfdd.econ-")
                raise metadata.Refusal(
                    "invalid_input" if econ else "shape", "/input" if econ else ""
                ) from error
        if selected in ("openfdd.reset-1", "openfdd.trim-1"):
            return _reset(selected, value, backend, dsn, lexical)
        return _economizer(selected, value, backend, dsn, lexical)
    except metadata.Refusal as error:
        return _error(error)
