"""Original-order shape, equipment identity and clock admission."""

from collections.abc import Mapping

import pandas as pd

from .admission import NumberToken, VPACCError, extras, fail, number, pointer
from .primitives.clock import ClockError, coordinate_microseconds

STEP = 60_000_000


def prepare(frame, cfg, hardware, *, wire=False):
    roles = cfg["roles"]
    if wire:
        if not isinstance(frame, Mapping):
            fail("invalid_configuration", "/frame")
        if "columns" not in frame:
            fail("missing_column", "/frame/columns")
        columns = frame["columns"]
        if not isinstance(columns, Mapping):
            fail("invalid_configuration", "/frame/columns")
        for column in roles.values():
            if column not in columns:
                fail("missing_column", pointer("/frame/columns", column))
        for key in ["timestamps", "equipment_ids"]:
            if key not in frame:
                fail("missing_column", "/frame/" + key)
        times, ids = frame["timestamps"], frame["equipment_ids"]
        if not isinstance(times, list):
            fail("invalid_configuration", "/frame/timestamps")
        n = len(times)
        if not isinstance(ids, list) or len(ids) != n:
            fail("invalid_configuration", "/frame/equipment_ids")
        for key, value in columns.items():
            if not isinstance(key, str) or not isinstance(value, list) or len(value) != n:
                fail("invalid_configuration", pointer("/frame/columns", key))
        extras(frame, ["timestamps", "columns", "equipment_ids"], "invalid_configuration", "/frame")
    else:
        if not isinstance(frame, pd.DataFrame):
            fail("invalid_configuration", "/frame")
        for column in roles.values():
            if column not in frame.columns or list(frame.columns).count(column) != 1:
                fail("missing_column", pointer("/frame/columns", column))
        if "equipment_id" not in frame.columns or list(frame.columns).count("equipment_id") != 1:
            fail("missing_column", "/frame/equipment_ids")
        times = list(frame.index)
        ids = list(frame["equipment_id"])
        columns = {column: list(frame[column]) for column in roles.values()}
    for i, identity in enumerate(ids):
        if not isinstance(identity, str) or identity != hardware:
            fail("invalid_binding", f"/frame/equipment_ids/{i}")
    ticks = []
    for i, stamp in enumerate(times):
        try:
            if isinstance(stamp, NumberToken):
                stamp = number(stamp)
            tick = coordinate_microseconds(stamp)
        except (ClockError, ValueError, TypeError, OverflowError, AttributeError):
            raise VPACCError("invalid_timestamp", f"/frame/timestamps/{i}") from None
        if ticks and (tick <= ticks[-1] or (tick - ticks[0]) % STEP):
            fail("invalid_timestamp", f"/frame/timestamps/{i}")
        ticks.append(tick)
    return ticks, {role: columns[column] for role, column in roles.items()}
