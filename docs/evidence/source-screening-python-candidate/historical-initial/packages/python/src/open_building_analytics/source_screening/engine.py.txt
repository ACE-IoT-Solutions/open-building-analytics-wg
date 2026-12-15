"""Unregistered native six-screen candidate; current rows with retrospective forward holds."""

from ..openfdd_profile._codec import CodecError, confirmation_reached
from .contracts import PROFILE, ScreeningError, binding, definition, parameters
from .frame import normalize
from .predicates import fan_on, raw_fault
from .summary import summarize


def evaluate_candidate(
    rule_id: str, frame: object, params: object = None, *, screening_binding: object
) -> dict:
    """Evaluate one fixed screen. The clock is the explicit DataFrame index, never a column."""
    rule = definition(rule_id)
    selected, threshold, startup_rows = parameters(rule, params)
    bound = binding(rule, screening_binding)
    _, rows, intervals = normalize(rule, frame, bound)
    fans = [fan_on(row) for row in rows]
    three_members = rule_id in ("openfdd.ahu-ducthi", "openfdd.cmd-1")
    require = selected.get("requireRunProof", 0.0)
    no_proof = not three_members and (
        (require >= 0.5 and not any(row.get("operating_status") is not None for row in rows))
        or not any(
            row.get("supply_fan_command") is not None
            or row.get("supply_fan_operating_status") is not None
            for row in rows
        )
    )
    raw, active = [], []
    for index, row in enumerate(rows):
        startup = index + 1 >= startup_rows and all(
            f is True for f in fans[max(0, index + 1 - startup_rows) : index + 1]
        )
        raw.append(raw_fault(rule_id, row, selected, fans[index], startup))
        proof = row.get("operating_status")
        active.append(
            three_members
            or (fans[index] is not None and (require < 0.5 or (proof is not None and proof > 0.05)))
        )
    confirmed = []
    elapsed = 0
    for index, (flag, (held, _)) in enumerate(zip(raw, intervals, strict=True)):
        if index == 0 or flag != raw[index - 1] or intervals[index - 1][1]:
            elapsed = 0
        elapsed += held
        confirmed.append(flag and confirmation_reached(elapsed, threshold))
    try:
        common, source = summarize(
            [i[0] for i in intervals], active, confirmed, no_proof, three_members
        )
    except CodecError as error:
        raise ScreeningError("source_execution_error", str(error), sqlstate="22003") from error
    return dict(
        profileId=PROFILE, raw=raw, confirmed=confirmed, summary=common, sourceSummary=source
    )
