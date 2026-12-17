"""Portable lexical VPACC transport; numerical tokens retain their owned phase."""

import json

from .admission import NumberToken


def _invalid_constant(value: str) -> None:
    raise ValueError("Non-JSON identifier")


def loads(request: str | bytes | bytearray):
    """Decode UTF-8 scalar-value strings with at most 127 nested containers.

    Check every lexical string, including values overwritten by a duplicate key.
    No numerical conversion, binding validation or typed-frame walk occurs here.
    """
    text = request if isinstance(request, str) else request.decode("utf-8")
    index = depth = 0
    while index < len(text):
        character = text[index]
        if character == '"':
            start = index
            index += 1
            while index < len(text):
                if text[index] == "\\":
                    index += 2
                elif text[index] == '"':
                    break
                else:
                    index += 1
            value = json.loads(text[start : index + 1])
            if any(0xD800 <= ord(point) <= 0xDFFF for point in value):
                raise ValueError("Unpaired Unicode surrogate")
        elif character in "[{":
            depth += 1
            if depth > 127:
                raise ValueError("VPACC JSON container depth exceeds 127")
        elif character in "]}":
            depth -= 1
        index += 1
    return json.loads(
        text,
        parse_int=NumberToken,
        parse_float=NumberToken,
        parse_constant=_invalid_constant,
    )
