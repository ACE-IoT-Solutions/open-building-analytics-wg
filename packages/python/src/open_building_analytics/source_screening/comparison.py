"""Strict report comparison for the five profile fields; never numerical screening."""

import struct
from typing import cast

FIELDS = ("profileId", "raw", "confirmed", "summary", "sourceSummary")


def _same_number(observed: object, wanted: int | float) -> bool:
    if type(observed) not in (int, float):
        return False
    try:
        return struct.pack(">d", float(cast(int | float, observed))) == struct.pack(
            ">d", float(wanted)
        )
    except (ValueError, TypeError, OverflowError):
        return False


def compare_five_fields(actual: dict, expected: dict) -> list[str]:
    errors = []

    def visit(observed, wanted, path):
        if isinstance(wanted, dict):
            if not isinstance(observed, dict) or set(observed) != set(wanted):
                errors.append(path + ": member set differs")
                return
            for name in wanted:
                visit(observed[name], wanted[name], path + "/" + name)
        elif isinstance(wanted, list):
            if not isinstance(observed, list) or len(observed) != len(wanted):
                errors.append(path + ": array shape differs")
                return
            for index, (a, b) in enumerate(zip(observed, wanted, strict=True)):
                visit(a, b, path + "/" + str(index))
        elif type(wanted) in (int, float):
            if not _same_number(observed, wanted):
                errors.append(path + ": binary64 value/type differs")
        elif type(observed) is not type(wanted) or observed != wanted:
            errors.append(path + ": exact value/type differs")

    for name in FIELDS:
        if name not in actual or name not in expected:
            errors.append("/" + name + ": required profile field absent")
        else:
            visit(actual[name], expected[name], "/" + name)
    return errors
