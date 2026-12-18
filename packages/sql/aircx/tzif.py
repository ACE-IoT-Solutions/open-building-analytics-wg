"""Decode authenticated TZif source DATA; SQL computes all dates/offset choices."""

import hashlib
import re
import struct

from . import metadata
from .errors import Refusal

NAME = re.compile(r"(?:<[A-Za-z0-9+\-]{3,}>|[A-Za-z]{3,})")
OFFSET = re.compile(r"([+-]?)([0-9]{1,3})(?::([0-9]{2})(?::([0-9]{2}))?)?")
RULE = re.compile(r"(?:J([0-9]{1,3})|([0-9]{1,3})|M([0-9]{1,2})\.([1-5])\.([0-6]))")


def _header(raw, position):
    if raw[position : position + 4] != b"TZif" or len(raw) < position + 44:
        raise ValueError("Invalid owned TZif header")
    counts = struct.unpack_from(">6I", raw, position + 20)
    return raw[position + 4 : position + 5], counts


def _length(counts, width):
    utc, standard, leap, transitions, types, chars = counts
    return transitions * (width + 1) + types * 6 + chars + leap * (width + 4) + standard + utc


def _clock_fields(text, position):
    match = OFFSET.match(text, position)
    if match is None:
        raise ValueError("Invalid TZif offset/time metadata")
    # Components remain source integers; SQL interprets POSIX sign/basis.
    return {
        "sign": -1 if match[1] == "-" else 1,
        "hours": int(match[2]),
        "minutes": int(match[3] or "0"),
        "seconds": int(match[4] or "0"),
    }, match.end()


def _rule(text, position):
    match = RULE.match(text, position)
    if match is None:
        raise ValueError("Invalid TZif recurrence metadata")
    value: dict[str, object]
    if match[1] is not None:
        value = {"kind": "julian-no-leap", "day": int(match[1])}
    elif match[2] is not None:
        value = {"kind": "ordinal", "day": int(match[2])}
    else:
        value = {
            "kind": "month-week-day",
            "month": int(match[3]),
            "week": int(match[4]),
            "weekday": int(match[5]),
        }
    position = match.end()
    clock = {"sign": 1, "hours": 2, "minutes": 0, "seconds": 0}
    basis = "w"
    if position < len(text) and text[position] == "/":
        clock, position = _clock_fields(text, position + 1)
        if position < len(text) and text[position] in "wsugz":
            basis, position = text[position], position + 1
    return dict(value, clock=clock, basis=basis), position


def footer(text):
    if not text:
        return None
    match = NAME.match(text)
    if match is None:
        raise ValueError("Invalid TZif standard abbreviation")
    standard_name = match[0]
    standard, position = _clock_fields(text, match.end())
    if position == len(text):
        return dict(standardName=standard_name, standard=standard, daylight=None)
    match = NAME.match(text, position)
    if match is None:
        raise ValueError("Invalid TZif daylight abbreviation")
    daylight_name, position = match[0], match.end()
    daylight = None
    if position < len(text) and text[position] != ",":
        daylight, position = _clock_fields(text, position)
    if position == len(text) or text[position] != ",":
        raise ValueError("Explicit owned daylight rules required")
    start, position = _rule(text, position + 1)
    if position == len(text) or text[position] != ",":
        raise ValueError("Missing TZif ending recurrence")
    end, position = _rule(text, position + 1)
    if position != len(text):
        raise ValueError("Unexpected TZif footer suffix")
    return dict(
        standardName=standard_name,
        standard=standard,
        daylightName=daylight_name,
        daylight=daylight,
        daylightDefault=daylight is None,
        start=start,
        end=end,
    )


def decode(raw):
    version, counts = _header(raw, 0)
    position, width = 44, 4
    if version in (b"2", b"3", b"4"):
        position += _length(counts, width)
        _, counts = _header(raw, position)
        position, width = position + 44, 8
    utc, standard, leap, count, type_count, char_count = counts
    code = ">q" if width == 8 else ">l"
    transitions = [struct.unpack_from(code, raw, position + i * width)[0] for i in range(count)]
    position += count * width
    indices = list(raw[position : position + count])
    position += count
    types = []
    for i in range(type_count):
        offset, daylight, abbreviation = struct.unpack_from(">lBB", raw, position + i * 6)
        types.append(dict(offsetSeconds=offset, daylight=bool(daylight), abbreviation=abbreviation))
    position += type_count * 6
    characters = raw[position : position + char_count]
    for row in types:
        begin = row["abbreviation"]
        if begin >= len(characters):
            raise ValueError("Invalid TZif abbreviation index")
        row["abbreviation"] = characters[begin:].split(b"\0", 1)[0].decode("ascii")
    position += char_count + leap * (width + 4) + standard + utc
    suffix = raw[position:]
    if width == 8:
        if not suffix.startswith(b"\n") or not suffix.endswith(b"\n"):
            raise ValueError("Invalid owned TZif footer framing")
        extension = footer(suffix[1:-1].decode("ascii"))
    else:
        if suffix:
            raise ValueError("Unexpected TZif v1 suffix")
        extension = None
    if len(indices) != count or any(index >= type_count for index in indices) or not types:
        raise ValueError("Invalid owned TZif transition types")
    if any(a >= b for a, b in zip(transitions, transitions[1:])):
        raise ValueError("Unordered TZif transition source")
    before = next((i for i, row in enumerate(types) if not row["daylight"]), 0)
    return dict(
        types=types,
        beforeType=before,
        transitions=list(zip(transitions, indices)),
        footer=extension,
    )


def selected(zone):
    manifest = metadata.data("calendar/_generated/manifest.json")
    if type(zone) is not str or zone not in manifest["zones"]:
        raise Refusal("unsupported_clock", "/binding/reportingTimezone")
    try:
        relative = "tzif/" + zone
        expected = manifest["files"][relative]
        body = (metadata.BASE / "_data/calendar" / relative).read_bytes()
        if len(body) != expected["bytes"] or hashlib.sha256(body).hexdigest() != expected["sha256"]:
            raise ValueError("Pinned IANA source bytes changed")
        return decode(body)
    except (OSError, ValueError, KeyError, struct.error) as error:
        raise Refusal("invalid_configuration", "/card/calendar") from error
