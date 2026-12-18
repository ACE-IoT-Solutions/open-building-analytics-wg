"""Rich native result projection; no host recurrence, duration arithmetic or status logic."""

PROFILE = "openfdd-economizer-postgres-16b34032-v1"
SUMMARY_NAMES = {
    "fault_seconds": "faultSeconds",
    "covered_seconds": "coveredSeconds",
    "active_seconds": "activeSeconds",
}
SOURCE_NAMES = {
    "fault_hours": "faultHours",
    "covered_hours": "coveredHours",
    "active_hours": "activeHours",
    "fault_pct": "faultPercent",
}


def result(timeline, common, source_rows, original_count):
    if len(timeline) != original_count:
        raise ValueError("Native timeline count differs")
    raw, confirmed = [], []
    for index, row in enumerate(timeline):
        if type(row["row_id"]) is not int or row["row_id"] != index:
            raise ValueError("Native timeline order differs")
        if type(row["raw_fault"]) is not bool or type(row["confirmed"]) is not bool:
            raise ValueError("Native rich flags must be Boolean")
        raw.append(row["raw_fault"])
        confirmed.append(row["confirmed"])
    if common["status"] not in ("not_assessed", "fault", "pass"):
        raise ValueError("Unknown native source-screening status")
    summary = {"status": common["status"], "reason": common["reason"]}
    for native, name in SUMMARY_NAMES.items():
        if type(common[native]) is not float:
            raise ValueError("Common seconds must be fetched native DOUBLE")
        summary[name] = common[native]
    if not original_count:
        if source_rows:
            raise ValueError("Empty source grouping unexpectedly returned rows")
        source = None
    else:
        if len(source_rows) != 1:
            raise ValueError("Bound source grouping must have exactly one row")
        source = {}
        for native, name in SOURCE_NAMES.items():
            value = source_rows[0][native]
            if value is not None and type(value) is not str:
                raise ValueError("Source NUMERIC display must remain text")
            source[name] = value
    return {
        "profileId": PROFILE,
        "raw": raw,
        "confirmed": confirmed,
        "summary": summary,
        "sourceSummary": source,
    }
