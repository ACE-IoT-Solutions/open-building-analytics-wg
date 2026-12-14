"""Source NUMERIC totals/scales and the separately specified common assessment projection."""

from typing import Any
from ._codec import PgNumeric, encode_source_summary, numeric_sum, seconds_from_microseconds

ZERO = PgNumeric(0, 1)  # Original SQL fallback literal 0.0.
HOUR = PgNumeric(36000, 1)
HUNDRED = PgNumeric(1000, 1)


def summarize(
    holds: list[int],
    active: list[bool],
    confirmed: list[bool],
    running: list[bool],
    no_proof: bool,
    capture: dict | None = None,
) -> tuple[dict[str, Any], dict[str, str | None] | None]:
    if not holds:
        if capture is not None:
            capture.update(
                suppression=dict(
                    noRunProof=no_proof,
                    insufficientRunningSamples=False,
                    runningSamples=0,
                    sampleCount=0,
                    runningSamplePercent=None,
                ),
                heldTotalsMicroseconds={
                    key: "0"
                    for key in [
                        "unsuppressedCovered",
                        "unsuppressedActive",
                        "unsuppressedConfirmed",
                        "covered",
                        "active",
                        "fault",
                    ]
                },
            )
        return dict(
            status="not_assessed",
            reason="no_data",
            activeSeconds=0,
            coveredSeconds=0,
            faultSeconds=0,
        ), None
    held_values = [PgNumeric(tick, 6) if tick else ZERO for tick in holds]
    held = numeric_sum(held_values)
    activity = numeric_sum(
        value if eligible else ZERO for value, eligible in zip(held_values, active, strict=True)
    )
    fault = numeric_sum(
        value if flag else ZERO for value, flag in zip(held_values, confirmed, strict=True)
    )
    assert held is not None and activity is not None and fault is not None
    running_samples = sum(running)
    running_percent = (running_samples / len(running)) * 100.0
    floor = running_percent < 5.0
    held_ticks = sum(holds)
    active_ticks = sum(tick for tick, eligible in zip(holds, active, strict=True) if eligible)
    fault_ticks = sum(tick for tick, flag in zip(holds, confirmed, strict=True) if flag)
    unsuppressed = dict(
        unsuppressedCovered=str(held_ticks),
        unsuppressedActive=str(active_ticks),
        unsuppressedConfirmed=str(fault_ticks),
    )
    if no_proof:
        source = dict(faultHours=None, coveredHours=ZERO, activeHours=ZERO, faultPercent=None)
        status, reason = "not_assessed", "source_no_run_proof"
        held_ticks = active_ticks = fault_ticks = 0
    else:
        percentage = HUNDRED.mul(fault).div(activity) if activity.coefficient else ZERO
        source = dict(
            faultHours=ZERO if floor else fault.div(HOUR),
            coveredHours=held.div(HOUR),
            activeHours=activity.div(HOUR),
            faultPercent=ZERO if floor else percentage,
        )
        if floor:
            status, reason = "not_assessed", "source_insufficient_running_samples"
            fault_ticks = 0
        elif active_ticks <= 0:
            status, reason = "not_assessed", "no_active_time"
        else:
            status, reason = ("fault" if fault_ticks > 0 else "pass"), None
    common = dict(
        status=status,
        reason=reason,
        faultSeconds=seconds_from_microseconds(fault_ticks),
        coveredSeconds=seconds_from_microseconds(held_ticks),
        activeSeconds=seconds_from_microseconds(active_ticks),
    )
    if capture is not None:
        capture.update(
            suppression=dict(
                noRunProof=no_proof,
                insufficientRunningSamples=floor,
                runningSamples=running_samples,
                sampleCount=len(running),
                runningSamplePercent=running_percent,
            ),
            heldTotalsMicroseconds={
                **unsuppressed,
                "covered": str(held_ticks),
                "active": str(active_ticks),
                "fault": str(fault_ticks),
            },
        )
    return common, encode_source_summary(source)
