"""Observed governing PG TEXT materialization boundary, after COMPLETE protocol validation."""

from .errors import Refusal


def representable_text(value):
    return "\x00" not in value and not any(0xD800 <= ord(char) <= 0xDFFF for char in value)


def validate(data):
    # Only these fields were sent as source TEXT. Site/witness remain opaque JSON metadata.
    strings = [data.equipment["id"]]
    strings.extend(value for value in data.columns.get("occupancy_status", ()) if value is not None)
    if any(not representable_text(value) for value in strings):
        raise Refusal(data.source, "source_execution", "", "Source execution failed.")
