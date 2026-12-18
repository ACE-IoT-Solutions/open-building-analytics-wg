"""Portable UTF8/scalar/127-container policy, preserving deferred numbers and NUL."""

import json

from .errors import Refusal
from .values import Number


def _scalars(value):
    if type(value) is str:
        if any(0xD800 <= ord(char) <= 0xDFFF for char in value):
            raise ValueError("Unpaired surrogate")
    elif type(value) is list:
        for item in value:
            _scalars(item)
    elif type(value) is dict:
        for key, item in value.items():
            _scalars(key)
            _scalars(item)


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        # Validate before duplicate-last replacement can discard an earlier value.
        _scalars(key)
        _scalars(value)
        result[key] = value
    return result


def _containers(text):
    depth, quoted, escaped = 0, False, False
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
        elif char in "[{":
            depth += 1
            if depth > 127:
                raise ValueError("Container budget")
        elif char in "]}":
            depth -= 1
    # Syntax, matching bracket kinds and incomplete strings belong to json.loads.


def loads(value):
    try:
        if type(value) is bytes:
            text = value.decode("utf-8", errors="strict")
        elif type(value) is str:
            value.encode("utf-8", errors="strict")
            text = value
        else:
            raise ValueError("Expected plain UTF8 bytes or scalar text")
        if text.startswith("\ufeff"):
            raise ValueError("BOM")
        _containers(text)
        result = json.loads(
            text,
            parse_int=Number,
            parse_float=Number,
            parse_constant=lambda _: (_ for _ in ()).throw(ValueError("Non-JSON number")),
            object_pairs_hook=_pairs,
        )
        _scalars(result)
        return result
    except (ValueError, UnicodeError, RecursionError) as error:
        raise Refusal("invalid_configuration", "") from error
