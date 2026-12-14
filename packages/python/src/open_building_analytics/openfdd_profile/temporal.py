"""Source row windows and retrospective current-forward confirmation, no virtual samples."""

from ._codec import confirmation_reached
from .frame import History
from .parameters import Parameters


def own_fan(row: dict[str, float | None]) -> bool | None:
    value = row.get("supply_fan_operating_status")
    if value is None:
        value = row.get("supply_fan_command")
    return None if value is None else value > 0.05


def readiness(fans: list[bool | None], source_id: str, p: Parameters) -> list[bool]:
    result = []
    consecutive = 0
    for index, fan in enumerate(fans):
        consecutive = consecutive + 1 if fan is True else 0
        if source_id == "FC7":
            ready = consecutive >= p.startup_rows
        elif source_id == "FC6":
            ready = consecutive >= p.mode_rows
        else:
            ready = consecutive >= min(p.mode_rows, index + 1)
            if source_id in {"FC3", "FC5", "FC8", "FC9"}:
                ready = ready and consecutive >= p.startup_rows
        result.append(ready)
    return result


def confirm(raw: list[bool], holds: list[int], history: History, p: Parameters) -> list[bool]:
    result = []
    total = 0
    for index, value in enumerate(raw):
        if index == 0 or value != raw[index - 1] or history.intervals[index - 1][1]:
            total = 0
        total += holds[index]
        result.append(value and confirmation_reached(total, p.confirmation))
    return result
