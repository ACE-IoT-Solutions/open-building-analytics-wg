"""Intern exact caller identities to opaque keys; never place NUL labels in PG TEXT."""

from . import engine, frame, parameters


def label_hex(label):
    # Fixed-width Unicode point representation preserves exact identity and literal
    # lexical order, including typed host strings. No normalization/replacement.
    return label.encode("utf-32-be", errors="surrogatepass").hex()


def _source_unit(unit, group):
    if unit == "°C":
        return "°F"
    if unit == "Pa":
        return "psi" if group == "hot-water" else "inH2O"
    return unit


def prepare(connection, backend, rows, columns, binding, spec, lexical):
    column_keys = {name: i for i, name in enumerate(columns)}
    definitions = [("proof", binding["proof"]["cohort"])]
    definitions += [(name, binding["cohorts"][name]) for name in sorted(binding["cohorts"])]
    definitions += [
        (name, entry)
        for name, entry in sorted(binding.get("optionalTargets", {}).items())
        if entry.get("kind") != "absent"
    ]
    selected = parameters.association(spec["conditionId"])
    cohort_labels, members, roles = {}, [], []
    mapped = set()
    for key, (role, cohort) in enumerate(definitions):
        cohort_labels[key] = cohort["cohortId"]
        source_unit = _source_unit(cohort["unit"], spec["groupId"])
        for ordinal, member in enumerate(cohort["members"], start=1):
            column = column_keys[member["column"]]
            mapped.add(column)
            members.append((key, ordinal, cohort["unit"], source_unit, column))
        roles.append(
            (
                role,
                key,
                label_hex(cohort["cohortId"]),
                role in spec["fullParent"]["requiredCohorts"],
                role == "proof",
                bool(selected and role == selected[0]),
                spec["conditionId"] == "aircx.hw.high-loop-pressure"
                and role == "outdoorTemperature",
            )
        )
    engine.relation(
        connection,
        backend,
        "aircx_members",
        ("cohort_id", "member_ordinal", "canonical_unit", "source_unit", "column_ordinal"),
        ("BIGINT", "BIGINT", "TEXT", "TEXT", "BIGINT"),
        members,
    )
    engine.relation(
        connection,
        backend,
        "aircx_roles",
        (
            "role_name",
            "cohort_id",
            "label_hex",
            "full_parent",
            "is_proof",
            "selected_target",
            "leaf_only",
        ),
        ("TEXT", "BIGINT", "TEXT", "BOOLEAN", "BOOLEAN", "BOOLEAN", "BOOLEAN"),
        roles,
    )
    values = [
        (i, column_keys[name], frame.cell(row["values"][name], lexical))
        for i, row in enumerate(rows)
        for name in columns
        if column_keys[name] in mapped
    ]
    engine.relation(
        connection,
        backend,
        "aircx_cells",
        ("row_ordinal", "column_ordinal", "value"),
        ("BIGINT", "BIGINT", "DOUBLE PRECISION"),
        values,
    )
    engine.relation(
        connection,
        backend,
        "aircx_condition",
        (
            "condition_id",
            "group_id",
            "proof_kind",
            "result_kind",
            "economizer_method",
            "selected_collector",
            "target_needed",
        ),
        ("TEXT", "TEXT", "TEXT", "TEXT", "TEXT", "TEXT", "BOOLEAN"),
        [
            (
                spec["conditionId"],
                spec["groupId"],
                binding["proof"]["kind"],
                spec["resultKind"],
                binding.get("economizerMethod"),
                spec["collectorIds"][0],
                selected is not None,
            )
        ],
    )
    companion = []
    if selected and spec["resultKind"] == "window" and spec["companionOrder"]:
        target = binding["optionalTargets"][selected[0]]
        unit = _source_unit(target.get("unit"), spec["groupId"])
        companion.append(
            (spec["companionOrder"][0], selected[1], target.get("kind") != "absent", unit)
        )
    engine.relation(
        connection,
        backend,
        "aircx_companion_settings",
        ("companion_id", "measured_role", "target_bound", "source_unit"),
        ("TEXT", "TEXT", "BOOLEAN", "TEXT"),
        companion,
    )
    schedule = binding.get("schedule", {"weekly": {}, "dateExceptions": {}})
    weekly = [
        (int(day) - 1, int(float(entry["startMinute"])), int(float(entry["endMinute"])))
        for day, intervals in schedule["weekly"].items()
        for entry in intervals
    ]
    exceptions = [
        (day, int(float(entry["startMinute"])), int(float(entry["endMinute"])))
        for day, intervals in schedule["dateExceptions"].items()
        for entry in intervals
    ]
    engine.relation(
        connection,
        backend,
        "aircx_schedule_weekly",
        ("weekday", "start_minute", "end_minute"),
        ("BIGINT", "BIGINT", "BIGINT"),
        weekly,
    )
    engine.relation(
        connection,
        backend,
        "aircx_schedule_exception_dates",
        ("date_label",),
        ("TEXT",),
        [(day,) for day in schedule["dateExceptions"]],
    )
    engine.relation(
        connection,
        backend,
        "aircx_schedule_exceptions",
        ("date_label", "start_minute", "end_minute"),
        ("TEXT", "BIGINT", "BIGINT"),
        exceptions,
    )
    return cohort_labels
