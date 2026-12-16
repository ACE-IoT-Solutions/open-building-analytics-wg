"""OA-1's five source columns only, with conditional PostgreSQL NUMERIC scales."""

from ..openfdd_profile._codec import PgNumeric, numeric_sum

ZERO = PgNumeric(0, 1)
HOUR = PgNumeric(36000, 1)
HUNDRED = PgNumeric(1000, 1)


def aggregate(equipment, holds, active, confirmed, skipped):
    if not holds:
        return None
    if skipped:
        return {
            "equipment_id": equipment,
            "fault_hours": None,
            "covered_hours": ZERO.text,
            "active_hours": ZERO.text,
            "fault_pct": None,
        }
    held = [PgNumeric(tick, 6) if tick else ZERO for tick in holds]
    coverage = numeric_sum(held)
    activity = numeric_sum(
        value if enabled else ZERO for value, enabled in zip(held, active, strict=True)
    )
    fault = numeric_sum(
        value if enabled else ZERO for value, enabled in zip(held, confirmed, strict=True)
    )
    assert coverage is not None and activity is not None and fault is not None
    return {
        "equipment_id": equipment,
        "fault_hours": fault.div(HOUR).text,
        "covered_hours": coverage.div(HOUR).text,
        "active_hours": activity.div(HOUR).text,
        "fault_pct": HUNDRED.mul(fault).div(activity).text if activity.coefficient else ZERO.text,
    }
