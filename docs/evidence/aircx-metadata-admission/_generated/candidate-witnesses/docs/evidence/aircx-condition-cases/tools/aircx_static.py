"""NONLIVE configuration/table semantic checks; no detector or collection evaluator."""

from copy import deepcopy
from datetime import date
import json
import math
from typing import Any, cast
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from aircx_clock import ContractError, calendar_context, load_zone, segment, sequence

ROOT = Path(__file__).resolve().parents[1]
PROPOSAL = ROOT.parent / "aircx-condition-proposal"
BASE = "https://oba.example/nonlive-aircx/"
SCHEMAS = {
    p.name: json.loads(p.read_text()) for p in (PROPOSAL / "schemas").glob("*.json")
}
REGISTRY = Registry().with_resources(
    (BASE + name, Resource.from_contents(value)) for name, value in SCHEMAS.items()
)
INDEX = json.loads((PROPOSAL / "condition-index.json").read_text())["conditions"]
CONDITIONS = {
    entry["conditionId"]: json.loads((PROPOSAL / entry["path"]).read_text())
    for entry in INDEX
}


def fail(code, path, message):
    raise ContractError(code, path, message)


def finite(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def schema_issues(name, value, prefix):
    schema = {"$ref": BASE + name} if isinstance(name, str) else name
    issues = []
    # jsonschema creates this concrete class dynamically; its stubs expose a protocol.
    validator_type = cast(Any, Draft202012Validator)
    for error in validator_type(schema, registry=REGISTRY).iter_errors(value):
        path = prefix + "".join("/" + segment(key) for key in error.absolute_path)
        if error.validator == "required" and isinstance(error.instance, dict):
            issues.extend(
                (path + "/" + segment(key), "required field missing")
                for key in error.validator_value
                if key not in error.instance
            )
        elif error.validator == "additionalProperties" and isinstance(
            error.instance, dict
        ):
            properties = error.schema.get("properties", {})
            issues.extend(
                (path + "/" + segment(key), "unknown field")
                for key in error.instance
                if key not in properties
            )
        else:
            issues.append((path, error.message))
    return issues


def schema_check(name, value, prefix, code):
    issues = schema_issues(name, value, prefix)
    if issues:
        path, message = min(issues)
        fail(code, path, message)


def selected(condition_id):
    if not isinstance(condition_id, str) or condition_id not in CONDITIONS:
        fail("unsupported_profile", "/conditionId", "unknown immutable condition")
    return deepcopy(CONDITIONS[condition_id])


def cohorts(binding):
    result = [("/binding/proof/cohort", binding["proof"]["cohort"])]
    result.extend(
        ("/binding/cohorts/" + segment(name), value)
        for name, value in sorted(binding["cohorts"].items())
    )
    result.extend(
        ("/binding/optionalTargets/" + segment(name), value)
        for name, value in sorted(binding.get("optionalTargets", {}).items())
        if value.get("kind") != "absent"
    )
    return result


def intervals(items, path):
    errors, previous_end = [], -1
    seen = set()
    for index, entry in enumerate(items):
        start, end = entry["startMinute"], entry["endMinute"]
        pair = start, end
        current = path + "/" + str(index)
        if pair in seen:
            errors.append((current, "duplicate local interval"))
        seen.add(pair)
        if pair == (0, 0):
            continue
        if start >= end:
            errors.append((current, "overnight intervals must be explicitly split"))
        elif start < previous_end:
            errors.append((current, "intervals must be ordered and nonoverlapping"))
        previous_end = end
    return errors


def validate_binding(condition_id, binding, *, pinned_timezones=None):
    condition = selected(condition_id)
    if not isinstance(binding, dict):
        fail("invalid_configuration", "/binding", "binding object required")
    if binding.get("profileId") != condition["profileId"]:
        fail("unsupported_profile", "/binding/profileId", "unknown condition policy")
    if binding.get("conditionId") != condition_id:
        fail(
            "condition_group_mismatch",
            "/binding/conditionId",
            "selected condition differs",
        )
    if binding.get("groupId") != condition["groupId"]:
        fail("condition_group_mismatch", "/binding/groupId", "binding group differs")
    root_schema = SCHEMAS["binding.schema.json"]
    branch = next(
        item
        for item in root_schema["oneOf"]
        if condition_id in item["properties"]["conditionId"]["enum"]
    )
    document = {
        "$schema": root_schema["$schema"],
        "$defs": root_schema["$defs"],
        **branch,
    }
    schema_check(document, binding, "/binding", "invalid_configuration")
    issues, cohort_ids, column_units = [], set(), {}
    if not finite(binding["intendedSamplePeriodSeconds"]):
        issues.append(
            ("/binding/intendedSamplePeriodSeconds", "finite intended cadence required")
        )
    for path, cohort in cohorts(binding):
        if cohort["cohortId"] in cohort_ids:
            issues.append((path + "/cohortId", "cohort IDs must be unique in binding"))
        cohort_ids.add(cohort["cohortId"])
        member_ids, columns = set(), set()
        for index, member in enumerate(cohort["members"]):
            current = path + "/members/" + str(index)
            if member["column"] == binding["identityColumn"]:
                issues.append(
                    (
                        current + "/column",
                        "reserved identity text cannot be numeric cohort signal",
                    )
                )
            if member["memberId"] in member_ids:
                issues.append(
                    (current + "/memberId", "member ID repeated within cohort")
                )
            if member["column"] in columns:
                issues.append((current + "/column", "column repeated within cohort"))
            member_ids.add(member["memberId"])
            columns.add(member["column"])
            if (
                member["column"] in column_units
                and column_units[member["column"]] != cohort["unit"]
            ):
                issues.append(
                    (
                        current + "/column",
                        "one table column cannot declare conflicting SI units",
                    )
                )
            column_units[member["column"]] = cohort["unit"]
    schedule = binding.get("schedule")
    if schedule:
        for day, items in schedule["weekly"].items():
            issues.extend(intervals(items, "/binding/schedule/weekly/" + day))
        for day, items in schedule["dateExceptions"].items():
            path = "/binding/schedule/dateExceptions/" + segment(day)
            try:
                date.fromisoformat(day)
            except ValueError:
                issues.append((path, "invalid Gregorian exception date"))
            issues.extend(intervals(items, path))
    try:
        zone = load_zone(
            binding["reportingTimezone"], pinned_directory=pinned_timezones
        )
    except ContractError as error:
        issues.append((error.path, str(error)))
        zone = None
    if issues:
        path, message = min(issues)
        fail("invalid_configuration", path, message)
    return condition, zone


def allowed_parameters(condition, binding):
    names = set(condition["parameterNames"])
    predicates = {
        "proof.kind=mean-speed": binding["proof"]["kind"] == "mean-speed",
        "economizerMethod=fixed-high-limit": binding.get("economizerMethod")
        == "fixed-high-limit",
        "associated target cohort bound": any(
            binding.get("optionalTargets", {})
            .get(companion.removesuffix("Tracking") + "Target", {})
            .get("members")
            is not None
            for companion in condition["companionOrder"]
            if companion.endswith("Tracking")
        ),
    }
    for label, keys in condition.get("bindingConditionalParameters", {}).items():
        if label not in predicates:
            raise RuntimeError("unreviewed static parameter scope")
        if predicates[label]:
            names.update(keys)
    return names


def validate_override_shape(condition, binding, overrides):
    if not isinstance(overrides, dict):
        fail("invalid_configuration", "/parameters", "override object required")
    permitted = allowed_parameters(condition, binding)
    issues = []
    for key, value in overrides.items():
        path = "/parameters/" + segment(key)
        if not isinstance(key, str) or key not in permitted:
            issues.append((path, "parameter is not functional for selected binding"))
        elif not finite(value):
            issues.append((path, "finite numeric binary64 override required"))
    if issues:
        path, message = min(issues)
        fail("invalid_configuration", path, message)
    schema_check(
        "parameters.schema.json",
        {"conditionId": condition["conditionId"], "parameters": overrides},
        "",
        "invalid_configuration",
    )


def validate_table(condition, binding, table, zone):
    schema_check("input.schema.json", table, "/input", "invalid_shape")
    columns = set(table["columns"])
    required = {binding["identityColumn"]}
    for _, cohort in cohorts(binding):
        required.update(member["column"] for member in cohort["members"])
    missing = required - columns
    if missing:
        name = min(missing, key=segment)
        fail(
            "missing_column",
            "/input/columns/" + segment(name),
            "bound table column absent",
        )
    for index, row in enumerate(table["rows"]):
        if set(row["values"]) != columns:
            fail(
                "invalid_shape",
                f"/input/rows/{index}/values",
                "row keys must exactly equal declared table columns",
            )
    labels = [row["values"][binding["identityColumn"]] for row in table["rows"]]
    for index, label in enumerate(labels):
        if not isinstance(label, str):
            fail(
                "invalid_shape",
                f"/input/rows/{index}/values/" + segment(binding["identityColumn"]),
                "original identity label must remain string",
            )
    for index, label in enumerate(labels):
        if label != binding["equipmentId"]:
            path = f"/input/rows/{index}/values/" + segment(binding["identityColumn"])
            code = (
                "mixed_equipment"
                if len(set(labels)) > 1
                else "equipment_identity_mismatch"
            )
            fail(code, path, "exact declared hardware identity required; no aliases")
    ticks = sequence(table["rows"])
    calendars = [
        calendar_context(
            tick,
            zone,
            require_bounds=condition["resultKind"] == "local-date",
            path=f"/input/rows/{index}/timestamp",
        )
        for index, tick in enumerate(ticks)
    ]
    return {"ticks": [str(value) for value in ticks], "calendarContexts": calendars}


def inspect_request(
    condition_id, binding, table, parameters=None, *, pinned_timezones=None
):
    """Construct validated static context only; never emit an assessment or window result."""
    from aircx_parameters import resolve_parameters

    condition, zone = validate_binding(
        condition_id, binding, pinned_timezones=pinned_timezones
    )
    resolved = resolve_parameters(
        condition, binding, {} if parameters is None else parameters
    )
    inspected = validate_table(condition, binding, table, zone)
    return {
        "conditionId": condition_id,
        "inputCount": len(table["rows"]),
        "resolvedParameters": resolved,
        **inspected,
    }
