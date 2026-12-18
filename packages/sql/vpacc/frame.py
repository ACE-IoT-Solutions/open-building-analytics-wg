"""Full original shape/identity admission before any clock or observation conversion."""

from .checks import extras, object_at
from .clock import admit
from .errors import Refusal, pointer
from .values import plain_object


def parse(value, definition, hardware, *, lexical=False):
    frame = object_at(value, "invalid_configuration", "/frame")
    if "columns" not in frame:
        raise Refusal("missing_column", "/frame/columns")
    columns = frame["columns"]
    if not plain_object(columns):
        raise Refusal("invalid_configuration", "/frame/columns")
    for column in definition["roles"].values():
        if column not in columns:
            raise Refusal("missing_column", pointer("/frame/columns", column))
    for name in ("timestamps", "equipment_ids"):
        if name not in frame:
            raise Refusal("missing_column", "/frame/" + name)
    timestamps = frame["timestamps"]
    if type(timestamps) is not list:
        raise Refusal("invalid_configuration", "/frame/timestamps")
    labels = frame["equipment_ids"]
    if type(labels) is not list or len(labels) != len(timestamps):
        raise Refusal("invalid_configuration", "/frame/equipment_ids")
    for name, cells in columns.items():
        if type(cells) is not list or len(cells) != len(timestamps):
            raise Refusal("invalid_configuration", pointer("/frame/columns", name))
    extras(frame, ("timestamps", "columns", "equipment_ids"), "invalid_configuration", "/frame")
    for i, label in enumerate(labels):
        if type(label) is not str or label != hardware:
            raise Refusal("invalid_binding", "/frame/equipment_ids/" + str(i))
    ticks = admit(timestamps, lexical=lexical)
    # Arrays remain owned plain containers, with original cell kinds unconverted.
    return ticks, columns
