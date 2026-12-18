"""Owned plain-frame transport; no pandas, oracle, resampling or SQL computation."""

from dataclasses import dataclass

from ..source_clock.utc import ClockError, economizer_epoch_tick, economizer_tick
from ..source_transport.json_values import Number, TransportError, finite_number, pointer
from .binding import BindingError

WEB = ("weather_service_air_temperature", "weather_service_air_dew_point_temperature")


class FrameError(ValueError):
    def __init__(self, code, path):
        self.code, self.path = code, path
        super().__init__(code)


@dataclass(frozen=True)
class Frame:
    ticks: tuple
    columns: dict


def _shape(value, path):
    if (
        type(value) is not dict
        or type(value.get("timestamps")) is not list
        or type(value.get("columns")) is not dict
    ):
        raise FrameError("invalid_input", path)
    timestamps, columns = value["timestamps"], value["columns"]
    for values in columns.values():
        if type(values) is not list or len(values) != len(timestamps):
            raise FrameError("invalid_input", path)
    return timestamps, columns


def _clock(value, path, lexical):
    try:
        if type(value) is str:
            return economizer_tick(value)
        if lexical and type(value) is Number:
            value = finite_number(value, lexical=True, typed_domain="econ")
        return economizer_epoch_tick(value)
    except (ClockError, TransportError) as error:
        raise FrameError("invalid_timestamp", path) from error


def _cell(value, lexical):
    try:
        return finite_number(value, lexical=lexical, typed_domain="econ")
    except TransportError:
        return None


def history(value, binding, config, *, lexical=False):
    timestamps, columns = _shape(value, "/input")
    for role in binding.roles:
        if role not in columns:
            raise BindingError("/economizerBinding/sourceRoleColumns/" + pointer(role))
    if "equipment_ids" in value:
        ids = value["equipment_ids"]
        if type(ids) is not list or len(ids) != len(timestamps):
            raise FrameError("invalid_input", "/input")
        if any(type(item) is not str or item != binding.equipment for item in ids):
            raise BindingError("/economizerBinding/equipmentId")
    # The adopted API also owns an explicitly supplied equipment_id identity column.
    if "equipment_id" in columns and any(
        type(item) is not str or item != binding.equipment for item in columns["equipment_id"]
    ):
        raise BindingError("/economizerBinding/equipmentId")
    ticks = []
    for index, raw in enumerate(timestamps):
        path = f"/timestamps/{index}"
        tick = _clock(raw, path, lexical)
        if ticks and tick <= ticks[-1]:
            raise FrameError("invalid_timestamp", path)
        ticks.append(tick)
    required = [r["name"] for r in config["roles"]["required"]]
    roles = set(required) | {r["name"] for r in config["roles"]["optional"]}
    admitted = {}
    for role in roles:
        # Explicit map membership, never canonical-looking extra-column fallback.
        if role in binding.roles:
            admitted[role] = [_cell(item, lexical) for item in columns[role]]
        else:
            admitted[role] = [None] * len(ticks)
    return Frame(tuple(ticks), admitted)


def weather(value, *, lexical=False):
    if value is None:
        return Frame((), {role: [] for role in WEB})
    timestamps, columns = _shape(value, "/weather")
    ticks = tuple(
        _clock(raw, f"/weather/timestamps/{i}", lexical) for i, raw in enumerate(timestamps)
    )
    admitted = {
        role: [_cell(item, lexical) for item in columns[role]]
        if role in columns
        else [None] * len(ticks)
        for role in WEB
    }
    # Keep duplicates/order for the native per-variable MAX and latest-prior query.
    return Frame(ticks, admitted)
