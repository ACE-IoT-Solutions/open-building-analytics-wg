"""Source-only JSON transport draft; no family admission or global Unicode policy."""

import json
import math
from numbers import Real
from dataclasses import dataclass


@dataclass(frozen=True)
class Number:
    # Deliberately not a str subclass: numeric tokens cannot alias equipment labels.
    spelling: str


class TransportError(ValueError):
    pass


def _constant(_token):
    raise TransportError("Non-JSON numerical constant")


def load(payload):
    """Last decoded duplicate wins; object insertion order stays the decoder's order."""
    if type(payload) is bytes:
        try:
            text = payload.decode("utf-8", errors="strict")
        except UnicodeDecodeError as error:
            raise TransportError("Invalid UTF-8") from error
    elif type(payload) is str:
        text = payload
    else:
        raise TransportError("Expected exact text or UTF-8 bytes")
    try:
        return json.loads(text, parse_int=Number, parse_float=Number, parse_constant=_constant)
    except (json.JSONDecodeError, RecursionError) as error:
        raise TransportError("Invalid complete JSON") from error


def finite_number(value, *, lexical=False, typed_domain="reset"):
    """Convert only a requested admitted field; never traverse unused numeric tokens."""
    if lexical and type(value) is Number:
        token = value.spelling
    elif (
        not lexical
        and not isinstance(value, bool)
        and (
            (typed_domain == "econ" and isinstance(value, Real))
            or (typed_domain == "reset" and isinstance(value, (int, float)))
        )
    ):
        token = value
    else:
        raise TransportError("Expected numerical kind")
    try:
        result = float(token)
    except (OverflowError, ValueError) as error:
        raise TransportError("Number outside binary64") from error
    if not math.isfinite(result):
        raise TransportError("Expected finite binary64")
    return result


def pointer(token):
    if type(token) is not str:
        raise TransportError("Expected exact object member name")
    return token.replace("~", "~0").replace("/", "~1")
