"""Exact native projection/identity restoration only; no detector or summary arithmetic."""

from .identities import restore_timeline

FLAGS = ("gap_after", "proof_active", "raw_fault", "confirmed")
SUMMARY = ("fault_hours", "covered_hours", "active_hours", "fault_pct")


def result(timeline_rows, summary_rows, originals, identities):
    ordered = restore_timeline(timeline_rows, len(originals))
    timeline = []
    for native, original in zip(ordered, originals, strict=True):
        equipment = identities.restore(native["partition_id"])
        if equipment != original.equipment:
            raise ValueError("Native partition disagrees with original row identity")
        record = {"equipment_id": equipment, "timestamp_utc": original.timestamp}
        for name in FLAGS:
            value = native[name]
            if type(value) is not int or value not in (0, 1):
                raise ValueError("Native source flags must be integer0/1")
            record[name] = value
        for name in ("held_seconds", "streak_elapsed"):
            value = native[name]
            if type(value) is not float:
                raise ValueError("Native duration must be fetched as DOUBLE")
            record[name] = value
        timeline.append(record)
    summaries, seen = [], set()
    for native in summary_rows:
        identity = native["partition_id"]
        equipment = identities.restore(identity)
        if identity in seen:
            raise ValueError("Duplicate native summary partition")
        seen.add(identity)
        record = {"equipment_id": equipment}
        for name in SUMMARY:
            value = native[name]
            if value is not None and type(value) is not str:
                raise ValueError("Native source summary must retain decimal text")
            record[name] = value
        summaries.append(record)
    if seen != set(identities.partition_ids):
        raise ValueError("Native summary partition membership differs")
    return {"timeline": timeline, "source_summary": summaries}
