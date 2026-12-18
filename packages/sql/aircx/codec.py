"""Owned lexical numbers and decoded member identities; no numerical preprocessing."""

import json

from .errors import Refusal


class Number(str):
    """A JSON numeric token, never an equipment/column/member string."""


def _scalar(value):
    if type(value) is str:
        if any(0xD800 <= ord(char) <= 0xDFFF for char in value):
            raise ValueError("Unicode scalar string required")
    elif type(value) is list:
        for item in value:
            _scalar(item)
    elif type(value) is dict:
        for key, item in value.items():
            _scalar(key)
            _scalar(item)


def _object(pairs):
    result = {}
    for key, value in pairs:
        # Validate lexical strings even when a later decoded duplicate shadows them.
        _scalar(key)
        _scalar(value)
        result[key] = value
    return result


def _containers(text):
    # Matches the ACTUAL pinned AIRCx Rust transport: root/empty containers
    # count, scalars do not. Scan before duplicate-last collapse.
    depth = 0
    quoted = False
    escaped = False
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
                raise ValueError("AIRCx lexical container budget exceeded")
        elif char in "]}":
            depth -= 1
            if depth < 0:
                raise ValueError("Unbalanced JSON")


def loads(raw):
    if type(raw) not in (str, bytes):
        raise Refusal("invalid_shape", "/request")
    try:
        text = raw.decode("utf-8", errors="strict") if type(raw) is bytes else raw
        _scalar(text)
        _containers(text)
        result = json.loads(
            text,
            parse_int=Number,
            parse_float=Number,
            parse_constant=lambda _: (_ for _ in ()).throw(ValueError("Not JSON")),
            object_pairs_hook=_object,
        )
        _scalar(result)
        return result
    except (UnicodeError, ValueError, RecursionError) as error:
        raise Refusal("invalid_shape", "/request") from error
