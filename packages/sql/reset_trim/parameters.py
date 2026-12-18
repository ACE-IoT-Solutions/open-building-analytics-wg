"""Fixed RESET/TRIM scalar admission; no confirmation arithmetic or rule predicates."""

from ..source_transport.json_values import TransportError, finite_number, pointer


class ParameterError(ValueError):
    def __init__(self, code, path):
        self.code, self.path = code, path
        super().__init__(code)


def poll_seconds(value, *, lexical=False):
    try:
        result = finite_number(value, lexical=lexical)
    except TransportError as error:
        raise ParameterError("poll", "/poll_seconds") from error
    if result < 1:
        raise ParameterError("poll", "/poll_seconds")
    return result


def parameters(supplied, definitions, *, lexical=False):
    """definitions is authenticated original profile metadata, never caller-provided."""
    if type(supplied) is not dict:
        raise ParameterError("shape", "/parameters")
    values = dict(supplied)
    if "require_operational_gate" in values:
        alias = values.pop("require_operational_gate")
        if "require_run_proof" not in values:
            values["require_run_proof"] = alias
    for retired in ("minimum_active_coverage_pct", "startup_delay_min"):
        if retired in values:
            raise ParameterError("retired_parameter", "/parameters/" + retired)
    result = {name: entry["default"] for name, entry in definitions.items()}
    for name, raw in values.items():
        path = "/parameters/" + pointer(name)
        if name not in definitions:
            raise ParameterError("unknown_parameter", path)
        try:
            value = finite_number(raw, lexical=lexical)
        except TransportError as error:
            raise ParameterError("parameter_number", path) from error
        entry = definitions[name]
        if not entry["min"] <= value <= entry["max"]:
            raise ParameterError("parameter_range", path)
        result[name] = value
    return result
