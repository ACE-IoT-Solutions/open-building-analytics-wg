"""Lossless source-number serialization; never assigns an assessment or suppression mask."""

from collections.abc import Mapping
from typing import overload
from .errors import CodecError
from .numeric import PgNumeric

FIELDS = {"faultHours", "coveredHours", "activeHours", "faultPercent"}
NULLABLE = {"faultHours", "faultPercent"}


@overload
def encode_source_summary(source: None) -> None: ...


@overload
def encode_source_summary(source: Mapping[str, object]) -> dict[str, str | None]: ...


def encode_source_summary(
    source: Mapping[str, object] | None,
) -> dict[str, str | None] | None:
    if source is None:
        return None
    if not isinstance(source, Mapping) or set(source) != FIELDS:
        raise CodecError("invalid_summary_shape", "Expected exactly four source summary fields")
    result = {}
    for name, value in source.items():
        if value is None:
            if name not in NULLABLE:
                raise CodecError(
                    "invalid_summary_value", "Covered and active source hours cannot be null"
                )
            result[name] = None
        elif not isinstance(value, PgNumeric) or value.coefficient < 0:
            raise CodecError("invalid_summary_value", "Expected a nonnegative exact source NUMERIC")
        else:
            result[name] = value.text
    return result


def exact_tick_text(ticks: int) -> str:
    if not isinstance(ticks, int) or isinstance(ticks, bool):
        raise CodecError("invalid_tick", "Exact tick diagnostics require an integer")
    return str(ticks)
