"""Complete ten-field transport graph from materialized native relations."""

from . import daily_output, engine, records
from . import serialization as wire

COLLECTOR_ORDER = (
    "CASE WHEN collector_id='econ.sensor.mixing' THEN 0 "
    "WHEN collector_id='econ.sensor.fully-open' THEN 1 ELSE 2 END"
)


def _observations(connection, backend, cohort_labels):
    unavailable = {}
    for value in wire.rows(
        connection,
        backend,
        "aircx_observation_unavailable",
        order=" ORDER BY row_ordinal,label_hex",
    ):
        unavailable.setdefault(value["row_ordinal"], []).append(cohort_labels[value["cohort_id"]])
    result = []
    for value in wire.rows(
        connection, backend, "aircx_observations", order=" ORDER BY row_ordinal"
    ):
        sensors = value["group_id"] == "economizer"
        result.append(
            {
                "timestampMicros": str(value["tick"]),
                "localDate": str(value["local_date"]),
                "proof": value["proof_state"],
                "parentEligibility": value["parent_state"],
                "collectionEligibility": value["collection_state"],
                "dailyEligibility": value["daily_state"],
                "reason": value["reason"],
                "unavailableCohortIds": unavailable.get(value["row_ordinal"], []),
                "sensorQualification": value["qualification"] if sensors else None,
                "sensorLatches": {"mixing": value["mixing_latch"], "fullyOpen": value["open_latch"]}
                if sensors
                else None,
                "sensorPassAtMicros": {
                    "mixing": str(value["mixing_pass"])
                    if value["mixing_pass"] is not None
                    else None,
                    "fullyOpen": str(value["open_pass"])
                    if value["open_pass"] is not None
                    else None,
                }
                if sensors
                else None,
            }
        )
    return result


def _pending(connection, backend, binding):
    calendars = {
        v["day_ordinal"]: v
        for v in engine.fetch(
            connection,
            backend,
            "SELECT *,DATE '1970-01-01'+CAST(local_day_number AS INTEGER) AS local_date "
            "FROM aircx_daily_quality WHERE destination_row IS NULL",
        )
    }
    result = []
    for value in wire.rows(
        connection,
        backend,
        "aircx_pending",
        extra=",last_tick-first_tick AS span_micros",
        order=" ORDER BY " + COLLECTOR_ORDER,
    ):
        calendar = None
        if value["day_ordinal"] is not None:
            calendar = wire.calendar(
                calendars[value["day_ordinal"]], binding["reportingTimezone"], pending=True
            )
        result.append(
            {
                "collectorId": value["collector_id"],
                "kind": value["kind"],
                "bounds": wire.bounds(value),
                "reason": value["reason"],
                "calendar": calendar,
                "qualityIssues": calendar["qualityIssues"] if calendar is not None else [],
            }
        )
    return result


def _aborted(connection, backend):
    result = []
    for value in wire.rows(
        connection,
        backend,
        "aircx_aborted",
        extra=",last_tick-first_tick AS span_micros",
        order=" ORDER BY interrupted_tick," + COLLECTOR_ORDER,
    ):
        result.append(
            {
                "collectorId": value["collector_id"],
                "bounds": wire.bounds(value),
                "interruptedAtMicros": str(value["interrupted_tick"]),
                "reason": value["reason"],
            }
        )
    return result


def _parameters(connection, backend):
    return {
        value["name"]: {
            "canonicalValue": value["canonical_value"],
            "canonicalUnit": value["canonical_unit"],
            "nominalSourceValue": value["nominal_default"],
            "sourceUnit": value["source_unit"],
            "effectiveWireValue": value["wire_value"],
            "wireHex": value["wire_value"].hex(),
            "explicitOverride": value["explicit_override"],
        }
        for value in wire.rows(connection, backend, "aircx_parameter_wire", order=" ORDER BY name")
    }


def output(connection, backend, spec, binding, input_count, cohort_labels):
    if spec["resultKind"] == "local-date":
        completed = (
            daily_output.unoccupied(connection, backend, spec, binding)
            if spec["conditionId"] == "aircx.air.unoccupied-fan-operation"
            else daily_output.ranges(connection, backend, spec, binding)
        )
    elif spec["conditionId"] == "aircx.econ.temperature-sensor-inconsistency":
        completed = records.sensors(connection, backend, spec)
    else:
        completed = records.windows(connection, backend, spec)
    return {
        "profileId": binding["profileId"],
        "conditionId": spec["conditionId"],
        "groupId": spec["groupId"],
        "equipmentId": binding["equipmentId"],
        "inputCount": input_count,
        "completedRecords": completed,
        "observationEligibility": _observations(connection, backend, cohort_labels),
        "pendingState": _pending(connection, backend, binding),
        "abortedBanks": _aborted(connection, backend),
        "parameterEvidence": _parameters(connection, backend),
    }
