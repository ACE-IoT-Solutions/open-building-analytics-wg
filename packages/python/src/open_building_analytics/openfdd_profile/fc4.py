"""Native source FC4 priority states, filtered destination entries and completed UTC hours."""

from ._codec import hour_bucket
from .frame import History
from .parameters import Parameters
from .predicates import C, D, H


def evaluate_hours(
    history: History, fans: list[bool | None], p: Parameters, capture: dict | None = None
) -> tuple[list[bool], list[bool], list[bool]]:
    enabled = p.wire["require_run_proof"] >= 0.5
    mode_bound = any(row.get("operating_mode_status") is not None for row in history.rows)
    known, on = [], []
    last_tick: int | None = None
    last_value: float | None = None
    for tick, row in zip(history.ticks, history.rows, strict=True):
        value = row.get("operating_mode_status")
        if value is not None:
            last_tick, last_value = tick, value
        known.append(not mode_bound or (last_tick is not None and tick - last_tick <= 3600000000))
        on.append(not mode_bound or (last_value is not None and last_value > 0.05))
    counts: dict[int, list[int]] = {}
    previous: int | None = None
    states: list[float | None] = [None] * len(history.rows)
    for index, (tick, row, fan) in enumerate(zip(history.ticks, history.rows, fans, strict=True)):
        proof = row.get("operating_status")
        if enabled and (proof is None or proof <= 0.05):
            continue
        cooling, damper, heating = row.get(C), row.get(D), row.get(H)
        if fan is not True:
            state = 0
        elif cooling is not None and cooling > 0.1:
            state = 3
        elif damper is not None and damper > 0.5:
            state = 2
        elif heating is not None and heating > 0:
            state = 4
        else:
            state = 1
        states[index] = float(state)
        hour_counts = counts.setdefault(hour_bucket(tick), [0, 0, 0, 0])
        if state and previous is not None and state != previous:
            hour_counts[state - 1] += 1
        previous = state
    raw = []
    for index, (tick, row) in enumerate(zip(history.ticks, history.rows, strict=True)):
        proof = row.get("operating_status")
        permitted = not enabled or (proof is not None and proof > 0.05)
        raw.append(
            permitted
            and known[index]
            and on[index]
            and max(counts.get(hour_bucket(tick), [0, 0, 0, 0])) > p.wire["delta_os_max"]
        )
    if capture is not None:
        capture.update(
            operatingState=states,
            modeKnown=[float(v) for v in known],
            modeOn=[float(v) for v in on],
        )
        for offset, name in enumerate(
            ["entriesMinOA", "entriesEconomizer", "entriesMechanical", "entriesHeating"]
        ):
            capture[name] = [
                float(counts.get(hour_bucket(tick), [0, 0, 0, 0])[offset]) for tick in history.ticks
            ]
    return raw, known, on
