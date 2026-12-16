"""Lazy JSON number input and ordinary JSON-compatible output."""

import json
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class NumberToken:
    text: str
    integer: bool


def reject_constant(text: str) -> Any:
    raise ValueError("non-JSON numeric constant: " + text)


def loads(text: str) -> Any:
    return json.loads(
        text,
        parse_int=lambda s: NumberToken(s, True),
        parse_float=lambda s: NumberToken(s, False),
        parse_constant=reject_constant,
    )


def dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=True, allow_nan=False, separators=(",", ":"))
