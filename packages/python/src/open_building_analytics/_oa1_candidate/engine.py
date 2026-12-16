"""Private handwritten batch OA-1 candidate; full rows evaluated, aggregate-only output."""

from ..openfdd_profile import arithmetic as pg
from ..openfdd_profile._codec import CodecError, confirmation_reached, forward_intervals
from .admission import Oa1Error, PROFILE, decode, preflight
from .input import binding, clocks, columns
from .parameters import parameters
from .summary import aggregate


def _fan(row):
    status = row["supply_fan_operating_status"]
    command = row["supply_fan_command"]
    return status > 0.05 if status is not None else command > 0.05 if command is not None else None


def _raw(row, fan, started, selected):
    proof = row["operating_status"]
    if selected.require >= 0.5 and (proof is None or proof <= 0.05):
        return False
    if fan is not True or not started:
        return False
    mixed = row["mixed_air_temperature"]
    returned = row["return_air_temperature"]
    outdoor = row["outdoor_air_intake_temperature"]
    if mixed is None or returned is None or outdoor is None:
        return False
    if abs(pg.sub(returned, outdoor)) <= selected.guard:
        return False
    minimum = row["outdoor_air_intake_minimum"]
    if minimum is None or minimum < 0 or minimum > 100:
        threshold = selected.minimum
    elif minimum == 0:
        threshold = None
    else:
        threshold = max(pg.sub(minimum, selected.margin), 0.0)
    # SQL still evaluates ratio when threshold is NULL: preserve its error path.
    numerator = pg.mul(100.0, pg.sub(mixed, returned))
    denominator = pg.sub(outdoor, returned)
    fraction = pg.div(numerator, denominator)
    return threshold is not None and fraction < threshold


def evaluate_raw(rule_id: object, raw: object, *, admission: object = None) -> dict:
    """Private strict JSON path; no registered package or capability dispatch uses it."""
    preflight(rule_id, admission)
    request = decode(raw)
    bound = binding(request)
    ticks = clocks(request["timestampUtc"])
    rows = columns(request, bound, len(ticks))
    selected = parameters(request["parameterization"])
    try:
        intervals = forward_intervals(ticks)
        fans = [_fan(row) for row in rows]
        skipped = (
            selected.require >= 0.5 and not any(r["operating_status"] is not None for r in rows)
        ) or not any(fan is not None for fan in fans)
        raw_flags, active = [], []
        consecutive = 0
        for row, fan in zip(rows, fans, strict=True):
            consecutive = consecutive + 1 if fan is True else 0
            raw_flags.append(_raw(row, fan, consecutive >= selected.startup_rows, selected))
            proof = row["operating_status"]
            active.append(
                fan is not None and (selected.require < 0.5 or (proof is not None and proof > 0.05))
            )
        confirmed = []
        elapsed = 0
        for index, (flag, (held, _)) in enumerate(zip(raw_flags, intervals, strict=True)):
            if index == 0 or flag != raw_flags[index - 1] or intervals[index - 1][1]:
                elapsed = 0
            elapsed += held
            confirmed.append(flag and confirmation_reached(elapsed, selected.confirmation))
        result = aggregate(
            bound["equipmentId"], [value[0] for value in intervals], active, confirmed, skipped
        )
    except CodecError as error:
        state = "22012" if error.code == "division_by_zero" else "22003"
        raise Oa1Error("source_execution_error", "", str(error), state) from error
    return {"profileId": PROFILE, "equipmentId": bound["equipmentId"], "aggregate": result}
