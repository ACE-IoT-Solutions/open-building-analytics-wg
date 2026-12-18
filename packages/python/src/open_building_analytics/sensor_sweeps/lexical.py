"""Owned scalar-Unicode JSON lexical policy; not a dataframe science limit."""

import json
from typing import cast

from .contracts import SweepError
from .integers import parse_integer


class IntegerLexeme(int):
    lexeme: str
    """Preserve the JSON integer spelling until the consuming input phase."""

    def __new__(cls, token):
        item = cast(IntegerLexeme, int.__new__(cls, parse_integer(token)))
        item.lexeme = token
        return item


class FloatLexeme(float):
    lexeme: str
    """Keep float-vs-integer ownership; ordinary float arithmetic is deferred."""

    def __new__(cls, token):
        item = cast(FloatLexeme, float.__new__(cls, token))
        item.lexeme = token
        return item


def no_constant(token: str):
    raise ValueError("Non-JSON identifier " + token)


def loads(raw: str | bytes | bytearray):
    try:
        if type(raw) not in {str, bytes, bytearray}:
            raise TypeError("JSON must be text or UTF-8 bytes")
        text = raw if type(raw) is str else bytes(raw).decode("utf-8")
        # Scalar Unicode is checked before duplicate-value ownership is resolved.
        depth = position = 0
        while position < len(text):
            point = text[position]
            if point == '"':
                start = position
                position += 1
                while position < len(text):
                    if text[position] == "\\":
                        position += 2
                    elif text[position] == '"':
                        break
                    else:
                        position += 1
                string = json.loads(text[start : position + 1])
                if any(0xD800 <= ord(char) <= 0xDFFF for char in string):
                    raise ValueError("Unpaired Unicode surrogate")
            elif point in "[{":
                depth += 1
                if depth > 127:
                    raise ValueError("Sensor wire JSON container depth exceeds 127")
            elif point in "]}":
                depth -= 1
            position += 1
        return json.loads(
            text, parse_int=IntegerLexeme, parse_float=FloatLexeme, parse_constant=no_constant
        )
    except (UnicodeError, ValueError, TypeError) as error:
        raise SweepError("invalid_input", "/", str(error)) from error
