"""Materialize pinned timezone/lexical DATA; execute the native calendar stages."""

from . import clock_lex, engine
from .errors import Refusal

CLOCK_FIELDS = (
    "row_ordinal",
    "kind",
    "epoch_micros",
    "year",
    "month",
    "day",
    "hour",
    "minute",
    "second",
    "microsecond",
    "lexical_error",
)


def _clock(clock):
    return tuple(clock.get(key, 0) for key in ("sign", "hours", "minutes", "seconds"))


def _zone_relations(connection, backend, zone):
    types = [
        (i, row["offsetSeconds"], i == zone["beforeType"]) for i, row in enumerate(zone["types"])
    ]
    engine.relation(
        connection,
        backend,
        "aircx_zone_types",
        ("type_ordinal", "offset_seconds", "is_before"),
        ("BIGINT", "BIGINT", "BOOLEAN"),
        types,
    )
    engine.relation(
        connection,
        backend,
        "aircx_zone_transitions",
        ("event_seconds", "type_ordinal"),
        ("BIGINT", "BIGINT"),
        zone["transitions"],
    )
    footer = zone["footer"]
    standard = _clock(footer["standard"]) if footer else (1, 0, 0, 0)
    daylight = _clock(footer.get("daylight") or {}) if footer else (1, 0, 0, 0)
    values = (
        footer is not None,
        bool(footer and "daylightName" in footer),
        *standard,
        bool(footer and footer.get("daylightDefault")),
        *daylight,
    )
    names = (
        "has_footer",
        "has_daylight",
        "standard_sign",
        "standard_hours",
        "standard_minutes",
        "standard_seconds",
        "daylight_default",
        "daylight_sign",
        "daylight_hours",
        "daylight_minutes",
        "daylight_seconds",
    )
    kinds = (
        "BOOLEAN",
        "BOOLEAN",
        "BIGINT",
        "BIGINT",
        "BIGINT",
        "BIGINT",
        "BOOLEAN",
        "BIGINT",
        "BIGINT",
        "BIGINT",
        "BIGINT",
    )
    engine.relation(connection, backend, "aircx_zone_footer", names, kinds, [values])
    rules = []
    if footer and "daylightName" in footer:
        for event in ("start", "end"):
            rule = footer[event]
            rules.append(
                (
                    event,
                    rule["kind"],
                    rule.get("day"),
                    rule.get("month"),
                    rule.get("week"),
                    rule.get("weekday"),
                    *_clock(rule["clock"]),
                    rule["basis"],
                )
            )
    engine.relation(
        connection,
        backend,
        "aircx_footer_rules",
        (
            "event_kind",
            "rule_kind",
            "rule_day",
            "rule_month",
            "rule_week",
            "rule_weekday",
            "clock_sign",
            "clock_hours",
            "clock_minutes",
            "clock_seconds",
            "basis",
        ),
        (
            "TEXT",
            "TEXT",
            "BIGINT",
            "BIGINT",
            "BIGINT",
            "BIGINT",
            "BIGINT",
            "BIGINT",
            "BIGINT",
            "BIGINT",
            "TEXT",
        ),
        rules,
    )


def _stage(connection, name):
    connection.execute((engine.BASE / "stages" / (name + ".sql")).read_text())


def prepare(connection, backend, rows, zone, daily):
    fields = []
    for i, row in enumerate(rows):
        value = clock_lex.fields(row)
        fields.append(
            (
                i,
                value["kind"],
                value["epoch"],
                value["year"],
                value["month"],
                value["day"],
                value["hour"],
                value["minute"],
                value["second"],
                value["microsecond"],
                value["error"],
            )
        )
    engine.relation(
        connection,
        backend,
        "aircx_clock_fields",
        CLOCK_FIELDS,
        ("BIGINT", "TEXT", *(["BIGINT"] * 8), "TEXT"),
        fields,
    )
    engine.relation(
        connection, backend, "aircx_calendar_config", ("daily",), ("BOOLEAN",), [(daily,)]
    )
    _zone_relations(connection, backend, zone)
    _stage(connection, "gregorian")
    _stage(connection, "calendar-footer")
    connection.execute(
        "CREATE TEMP TABLE aircx_zone_requests AS "
        "SELECT row_ordinal AS point_ordinal, tick FROM aircx_utc_ticks"
    )
    _stage(connection, "calendar-offsets")
    _stage(connection, "calendar-local")
    _stage(connection, "calendar-midnight")
    for table in (
        "aircx_zone_requests",
        "aircx_zone_seconds",
        "aircx_zone_last",
        "aircx_zone_candidates",
        "aircx_zone_matches",
    ):
        connection.execute("DROP TABLE " + table)
    connection.execute(
        "CREATE TEMP TABLE aircx_zone_requests AS "
        "SELECT point_ordinal, candidate_tick AS tick FROM aircx_midnight_candidates "
        "WHERE candidate_tick BETWEEN CAST(-62135596800000000 AS BIGINT) "
        "AND CAST(253402300799999999 AS BIGINT)"
    )
    _stage(connection, "calendar-offsets")
    _stage(connection, "calendar-finish")
    bad = engine.fetch(
        connection,
        backend,
        "SELECT row_ordinal, error_code FROM aircx_clock_results "
        "WHERE error_code IS NOT NULL ORDER BY row_ordinal LIMIT 1",
    )
    if bad:
        raise Refusal(
            bad[0]["error_code"], "/input/rows/" + str(bad[0]["row_ordinal"]) + "/timestamp"
        )


def hours(connection):
    _stage(connection, "calendar-hours")
    for table in (
        "aircx_zone_requests",
        "aircx_zone_seconds",
        "aircx_zone_last",
        "aircx_zone_candidates",
        "aircx_zone_matches",
    ):
        connection.execute("DROP TABLE " + table)
    connection.execute(
        "CREATE TEMP TABLE aircx_zone_requests AS "
        "SELECT point_ordinal,candidate_tick AS tick FROM aircx_hour_candidates"
    )
    _stage(connection, "calendar-offsets")
    _stage(connection, "calendar-hours-finish")
