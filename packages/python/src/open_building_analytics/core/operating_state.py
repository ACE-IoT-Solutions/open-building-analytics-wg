"""Native, explicit G36 topology classification at the input binding boundary."""

from collections.abc import Mapping, Sequence
from numbers import Real
from typing import Any, cast

from .gates import finite
from .operating_state_binding import Binding, BindingError, parse_binding, pointer


def _scalar(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    try:
        return finite(value)
    except OverflowError:
        return None


def _vector(value: Any) -> bool:
    return (
        not isinstance(value, (str, bytes, Mapping))
        and hasattr(value, "__len__")
        and hasattr(value, "__getitem__")
        and getattr(value, "ndim", 1) == 1
    )


def _row(
    state: int | None, assessment: str, reason: str | None = None, column: str | None = None
) -> dict:
    return {"state": state, "assessment": assessment, "reason": reason, "input": column}


def _classify(binding: Binding, values: dict[str, float | None]) -> dict:
    proof = values[binding.proof.column]
    if proof is None:
        return _row(None, "unknown", "run_proof_unknown", binding.proof.column)
    if binding.proof.source == "command" and not 0 <= proof <= 100:
        return _row(None, "unknown", "invalid_input", binding.proof.column)
    if proof <= binding.proof.threshold:
        return _row(None, "equipment_off", "run_proof_false")
    if binding.mode == "supplied":
        assert binding.state_column is not None
        state = values[binding.state_column]
        if state is None:
            return _row(None, "unknown", "missing_input", binding.state_column)
        if state not in (1, 2, 3, 4, 5):
            return _row(None, "unknown", "invalid_state", binding.state_column)
        return _row(int(state), "classified")
    percent_columns = binding.columns() - {binding.proof.column}
    # A column can intentionally bind both proof and a percent command/endpoint.
    percent_columns.update(
        name
        for name in (
            binding.heating_column,
            binding.cooling_column,
            binding.damper_column,
            binding.endpoint.column if binding.endpoint else None,
        )
        if name is not None
    )
    for column in sorted(percent_columns):
        value = values[column]
        if value is None:
            return _row(None, "unknown", "missing_input", column)
        if not 0 <= value <= 100:
            return _row(None, "unknown", "invalid_input", column)
    heat = values[binding.heating_column] if binding.heating_column is not None else 0.0
    cool = values[binding.cooling_column] if binding.cooling_column is not None else 0.0
    assert binding.damper_column is not None
    damper = values[binding.damper_column]
    minimum, full = 0.0, 100.0
    if binding.endpoint is not None:
        endpoint = binding.endpoint
        minimum = values[endpoint.column] if endpoint.column is not None else endpoint.constant
        full = 0.0 if binding.topology == "return_fan" else 100.0
    assert heat is not None and cool is not None and damper is not None and minimum is not None
    matches = []
    if heat > 0 and cool == 0 and damper == minimum:
        matches.append(1)
    if heat == 0 and cool == 0 and min(minimum, full) < damper < max(minimum, full):
        matches.append(2)
    if heat == 0 and cool > 0 and damper == full:
        matches.append(3)
    if heat == 0 and cool > 0 and damper == minimum:
        matches.append(4)
    if len(matches) > 1:
        return _row(None, "unknown", "ambiguous_state")
    return _row(matches[0] if matches else 5, "classified")


def classify_operating_state(binding: Any, inputs: Mapping[str, Any]) -> dict:
    """Return original-row states or a structural error, without implicit bindings.

    Inputs contain UTC Unix-second ``timestamps`` and equally sized numerical ``columns``.
    Missing/nonfinite cells remain unknown. Binding configuration is separate from rule params.
    """
    try:
        compiled = parse_binding(binding)
        if not isinstance(inputs, Mapping):
            raise BindingError("invalid_input_shape", "")
        columns, times = inputs.get("columns"), inputs.get("timestamps")
        if not isinstance(columns, Mapping):
            raise BindingError("invalid_input_shape", "/columns")
        missing = [
            f"/columns/{pointer(name)}" for name in compiled.columns() if name not in columns
        ]
        if missing:
            raise BindingError("missing_column", min(missing))
        if not _vector(times):
            raise BindingError("invalid_input_shape", "/timestamps")
        time_values = cast(Sequence[Any], times)
        malformed = [
            f"/columns/{pointer(str(name))}"
            for name, values in columns.items()
            if not _vector(values) or len(values) != len(time_values)
        ]
        if malformed:
            raise BindingError("invalid_input_shape", min(malformed))
        timestamps: list[float] = []
        for index, value in enumerate(time_values):
            now = _scalar(value)
            if now is None or (timestamps and now <= timestamps[-1]):
                raise BindingError("invalid_timestamp", f"/rows/{index}")
            timestamps.append(now)
        names = compiled.columns()
        rows = [
            _classify(compiled, {name: _scalar(columns[name][index]) for name in names})
            for index in range(len(timestamps))
        ]
        return {"rows": rows}
    except BindingError as error:
        return {"error": {"code": error.code, "path": error.path}}
