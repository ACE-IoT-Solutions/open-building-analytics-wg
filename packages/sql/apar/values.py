"""Owned literal values and typed APAR errors; no numerical screening logic."""

import json
import math
from dataclasses import dataclass
from typing import NoReturn


@dataclass(frozen=True)
class Number:
    """An owned JSON/ASCII-CSV number token stays distinct from a literal string."""

    lexeme: str


class AparError(ValueError):
    """Stable boundary refusal, kept separate from backend/process failures."""

    def __init__(self, code: str, path: str, message: str) -> None:
        super().__init__(message)
        self.code, self.path, self.message = code, path, message

    def record(self) -> dict[str, str]:
        return dict(code=self.code, path=self.path, message=self.message)


def fail(path: str, message: str, code: str = "invalid_configuration") -> NoReturn:
    raise AparError(code, path, message)


def pointer(parent, name):
    return parent + "/" + name.replace("~", "~0").replace("/", "~1")


def numeric(value, *, lexical=False) -> float | None:
    """Finite ordinary typed numbers or owned JSON tokens, without caller coercion."""
    if lexical and type(value) is Number and type(value.lexeme) is str:
        value = value.lexeme
    elif type(value) not in (int, float):
        return None
    try:
        result = float(value)
    except (OverflowError, ValueError):
        return None
    return result if math.isfinite(result) else None


def decode(source):
    """Decode JSON syntax only; duplicate members use last decoded occurrence.

    This new SQL lexical route is not a claim of arbitrary cross-port JSON parity.
    No VPACC resource-depth or scalar-string amendment is implicitly inherited.
    """
    if type(source) is bytes:
        try:
            source = source.decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            fail("", "Require UTF-8 JSON bytes")
    if type(source) is not str:
        fail("", "Require JSON text or UTF-8 bytes")

    def non_json_constant(_):
        fail("", "Non-JSON numeric constant")

    try:
        return json.loads(
            source,
            parse_int=Number,
            parse_float=Number,
            parse_constant=non_json_constant,
        )
    except (json.JSONDecodeError, RecursionError):
        fail("", "Invalid JSON syntax")


def object_keys(value, required, optional, path, *, code="invalid_configuration"):
    """Closed ordinary object; missing members then unknown members in key order."""
    if type(value) is not dict or any(type(key) is not str for key in value):
        fail(path, "Expected an object with string keys", code)
    for name in sorted(set(required) - value.keys()):
        fail(pointer(path, name), "Required field missing", code)
    for name in sorted(value.keys() - set(required) - set(optional)):
        fail(pointer(path, name), "Unknown field", code)


def text(value, path):
    if type(value) is not str or not value:
        fail(path, "Expected a nonempty string")
    return value
