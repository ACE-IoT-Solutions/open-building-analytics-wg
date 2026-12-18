"""Nest fetched native scalar relations only; no time, predicate or summary arithmetic."""

from .errors import PROFILE

SUMMARY = {
    "SCHED-1": ("fault_hours", "covered_hours", "fault_pct"),
    "SCHED-MOTOR-OFFHRS": ("fault_hours", "covered_hours", "fault_pct"),
    "SCHED-247": (
        "fault_hours",
        "covered_hours",
        "fault_pct",
        "window_hours",
        "proven_on_hours",
        "proven_off_hours",
        "unknown_hours",
        "assessment",
    ),
    "SHORT-CYCLE": ("fault_hours", "covered_hours", "fault_pct", "assessment"),
}


def body(data, rows, summary):
    if len(rows) != len(data.clocks) or set(summary) != set(SUMMARY[data.source]):
        raise RuntimeError("Native schedule/runtime output membership differs")
    if [row["row_no"] for row in rows] != list(range(len(data.clocks))):
        raise RuntimeError("Native schedule/runtime row identity differs")
    if any(type(row["raw"]) is not bool or type(row["confirmed"]) is not bool for row in rows):
        raise RuntimeError("Native schedule/runtime trace flags are not BOOLEAN")
    return {
        "profile": PROFILE,
        "ruleId": data.source,
        "equipmentId": data.equipment["id"],
        "summary": summary,
        "trace": {
            "timestampUtc": data.clocks,
            "raw": [row["raw"] for row in rows],
            "confirmed": [row["confirmed"] for row in rows],
            "heldSeconds": [row["held_seconds"] for row in rows],
            "countedSeconds": [row["counted_seconds"] for row in rows],
        },
    }
