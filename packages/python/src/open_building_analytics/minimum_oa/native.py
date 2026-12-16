"""Native OA-1 orchestration after real public admission; no test admission descriptor."""

from .._oa1_candidate.admission import Oa1Error, decode
from .._oa1_candidate.engine import _fan, _raw
from .._oa1_candidate.parameters import parameters
from .._oa1_candidate.summary import aggregate
from ..openfdd_profile._codec import CodecError, confirmation_reached, forward_intervals
from .errors import MinimumOaError, PROFILE
from .input import prepare

SOURCE_MESSAGE = "Source float8 arithmetic is not representable."


def evaluate(raw):
    try:
        request = decode(raw)
        bound, ticks, rows = prepare(request)
        selected = parameters(request["parameterization"])
        intervals = forward_intervals(ticks)
        fans = [_fan(row) for row in rows]
        skipped = (
            selected.require >= 0.5 and not any(r["operating_status"] is not None for r in rows)
        ) or not any(f is not None for f in fans)
        raw_flags, active = [], []
        consecutive = 0
        for row, fan in zip(rows, fans, strict=True):
            consecutive = consecutive + 1 if fan is True else 0
            raw_flags.append(_raw(row, fan, consecutive >= selected.startup_rows, selected))
            proof = row["operating_status"]
            active.append(
                fan is not None and (selected.require < 0.5 or (proof is not None and proof > 0.05))
            )
        confirmed, elapsed = [], 0
        for index, (flag, (held, _)) in enumerate(zip(raw_flags, intervals, strict=True)):
            if index == 0 or flag != raw_flags[index - 1] or intervals[index - 1][1]:
                elapsed = 0
            elapsed += held
            confirmed.append(flag and confirmation_reached(elapsed, selected.confirmation))
        result = aggregate(
            bound["equipmentId"], [v[0] for v in intervals], active, confirmed, skipped
        )
    except Oa1Error as error:
        message = (
            "Request must be strict UTF-8 JSON." if error.code == "strict_json" else str(error)
        )
        raise MinimumOaError(error.code, error.path, message) from error
    except CodecError as error:
        if error.code == "division_by_zero":
            raise RuntimeError("Unreachable OA-1 source zero-division invariant") from error
        raise MinimumOaError("source_execution_error", "", SOURCE_MESSAGE, "22003") from error
    return {"profileId": PROFILE, "equipmentId": bound["equipmentId"], "aggregate": result}
