"""Strict public transport before semantic phases, preserving numeric lexical kinds."""

import json
from decimal import Decimal
from typing import Any, cast

from .errors import CondenserWaterError


def _bad(message: str) -> None:
    raise ValueError(message)


def _pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("Duplicate decoded key")
        result[key] = value
    return result


def _strings(value: Any) -> None:
    if isinstance(value, str) and any(0xD800 <= ord(char) <= 0xDFFF for char in value):
        raise ValueError("Unpaired Unicode surrogate")
    if isinstance(value, dict):
        for key, item in value.items():
            _strings(key)
            _strings(item)
    elif isinstance(value, list):
        for item in value:
            _strings(item)


def parse(raw: object) -> Any:
    if type(raw) not in (str, bytes, bytearray):
        raise CondenserWaterError("request_shape", "", "Expected strict JSON text or UTF8 bytes.")
    try:
        text = (
            raw
            if type(raw) is str
            else cast(bytes | bytearray, raw).decode("utf8", errors="strict")
        )
        quoted = escaped = False
        depth = 0
        for char in text:
            if quoted:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
            elif char == '"':
                quoted = True
            elif char in "{[":
                depth += 1
                if depth > 96:
                    raise ValueError("Maximum96 open containers")
            elif char in "}]":
                depth -= 1
        value = json.loads(
            text,
            parse_int=Decimal,
            parse_float=Decimal,
            object_pairs_hook=_pairs,
            parse_constant=_bad,
        )
        _strings(value)
        return value
    except (UnicodeError, ValueError, RecursionError) as error:
        raise CondenserWaterError("strict_json", "", "Request must be strict JSON.") from error
