"""Source-specific three/four NUMERIC members and pre-hour common SI counters."""

from ..openfdd_profile._codec import PgNumeric, numeric_sum, seconds_from_microseconds

ZERO = PgNumeric(0, 1)
HOUR = PgNumeric(36000, 1)
HUNDRED = PgNumeric(1000, 1)


def summarize(
    holds: list[int], active: list[bool], confirmed: list[bool], no_proof: bool, three_members: bool
) -> tuple[dict, dict | None]:
    if not holds:
        return dict(
            status="not_assessed",
            reason="no_data",
            activeSeconds=0.0,
            coveredSeconds=0.0,
            faultSeconds=0.0,
        ), None
    values = [PgNumeric(hold, 6) if hold else ZERO for hold in holds]
    covered = numeric_sum(values)
    activity = numeric_sum(v if a else ZERO for v, a in zip(values, active, strict=True))
    fault = numeric_sum(v if c else ZERO for v, c in zip(values, confirmed, strict=True))
    assert covered is not None and activity is not None and fault is not None
    covered_ticks = sum(holds)
    active_ticks = sum(v for v, a in zip(holds, active, strict=True) if a)
    fault_ticks = sum(v for v, c in zip(holds, confirmed, strict=True) if c)
    if no_proof:
        source = dict(
            faultHours=None, coveredHours=ZERO.text, activeHours=ZERO.text, faultPercent=None
        )
        covered_ticks = active_ticks = fault_ticks = 0
        status, reason = "not_assessed", "source_no_run_proof"
    else:
        denominator = covered if three_members else activity
        percentage = (
            HUNDRED.mul(fault).div(denominator).text
            if denominator.coefficient
            else (None if three_members else ZERO.text)
        )
        source = dict(
            faultHours=fault.div(HOUR).text,
            coveredHours=covered.div(HOUR).text,
            faultPercent=percentage,
        )
        if not three_members:
            source["activeHours"] = activity.div(HOUR).text
        if active_ticks <= 0:
            status, reason = "not_assessed", "no_active_time"
        else:
            status, reason = ("fault" if fault_ticks else "pass"), None
    common = dict(
        status=status,
        reason=reason,
        activeSeconds=seconds_from_microseconds(active_ticks),
        coveredSeconds=seconds_from_microseconds(covered_ticks),
        faultSeconds=seconds_from_microseconds(fault_ticks),
    )
    return common, source
