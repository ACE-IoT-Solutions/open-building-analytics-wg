"""Full19 logical Source record and parity tuple, without lossy wire projection."""

from ..zone_shared.evidence import hours

BODY_FIELDS = (
    "rule_id",
    "equipment_id",
    "status",
    "applicable",
    "site_id",
    "building_id",
    "equipment_type",
    "missing_roles",
    "fault_hours",
    "fault_pct",
    "sample_count",
    "fault_sample_count",
    "metrics",
    "notes",
    "params_fingerprint",
)


def logical19(result):
    # Values remain actual dictionaries/Series; an observer must save this whole
    # returned object before typed projection, never reconstruct omitted locals.
    record = {key: result.body[key] for key in BODY_FIELDS}
    record.update(
        debug=None, raw_fault=result.raw, confirmed_fault=result.confirmed, plot_series=result.plots
    )
    return record


def parity_tuple(result, poll=300.0):
    status = result.body["status"]
    if status == "PASS":
        metric = 0.0
    elif result.confirmed is not None and status == "FAULT":
        metric = hours(result.confirmed, poll)
    else:
        metric = result.body["fault_hours"]
    return metric, str(status), logical19(result)
