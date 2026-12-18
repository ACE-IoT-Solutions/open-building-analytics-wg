"""Closed commissioned metadata and escaped-pointer priority, without detector arithmetic."""

from datetime import date
import math
import re

from . import metadata, tzif
from .codec import Number
from .errors import PROFILE, Refusal, pointer

AIR = {"supplyTemperature": "°C", "ductPressure": "Pa", "zoneDampers": "%", "zoneReheat": "%"}
HW = {
    "loopPressure": "Pa",
    "supplyWaterTemperature": "°C",
    "returnWaterTemperature": "°C",
    "pumpCommands": "%",
}
ECON = {
    "outdoorTemperature": "°C",
    "returnTemperature": "°C",
    "mixedTemperature": "°C",
    "coolingCommand": "%",
    "outdoorDamperCommand": "%",
}
OPTIONS = {
    "airside": {"supplyTemperatureTarget": "°C", "ductPressureTarget": "Pa"},
    "hot-water": {"loopPressureTarget": "Pa", "supplyWaterTemperatureTarget": "°C"},
}
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z", re.ASCII)


def number(value, lexical):
    if type(value) not in (int, float) and not (lexical and type(value) is Number):
        return None
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (OverflowError, ValueError):
        return None


class Issues:
    def __init__(self):
        self.items = []

    def add(self, path, code="invalid_configuration"):
        self.items.append((path, code))

    def obj(self, value, required, optional, path):
        if type(value) is not dict:
            self.add(path)
            return False
        if any(type(key) is not str for key in value):
            self.add(path)
            return False
        for key in set(value) - set(required) - set(optional):
            self.add(path + "/" + pointer(key))
        for key in set(required) - set(value):
            self.add(path + "/" + pointer(key))
        return True

    def text(self, value, path):
        if type(value) is not str or not value:
            self.add(path)

    def finish(self):
        if self.items:
            path, code = min(self.items)
            raise Refusal(code, path)


def _cohort(issues, value, units, path, identity):
    if not issues.obj(value, ("cohortId", "unit", "members", "scopeProvenance"), (), path):
        return
    for key in ("cohortId", "scopeProvenance"):
        issues.text(value.get(key), path + "/" + key)
    if type(value.get("unit")) is not str or value["unit"] not in units:
        issues.add(path + "/unit")
    members = value.get("members")
    if type(members) is not list or not members:
        issues.add(path + "/members")
        return
    for i, member in enumerate(members):
        here = path + "/members/" + str(i)
        if not issues.obj(member, ("memberId", "equipmentId", "column", "provenance"), (), here):
            continue
        for key in ("memberId", "equipmentId", "column", "provenance"):
            issues.text(member.get(key), here + "/" + key)
        if (
            type(member.get("column")) is str
            and type(identity) is str
            and member["column"] == identity
        ):
            issues.add(here + "/column")


def _intervals(issues, value, path, lexical):
    if type(value) is not list:
        issues.add(path)
        return
    previous_end = -1
    seen = set()
    for i, interval in enumerate(value):
        here = path + "/" + str(i)
        if not issues.obj(interval, ("startMinute", "endMinute"), (), here):
            continue
        normalized = {}
        for key, maximum in (("startMinute", 1439), ("endMinute", 1440)):
            number_value = number(interval.get(key), lexical)
            if (
                number_value is None
                or not number_value.is_integer()
                or not 0 <= number_value <= maximum
            ):
                issues.add(here + "/" + key)
            else:
                normalized[key] = int(number_value)
        if len(normalized) == 2:
            start, end = normalized["startMinute"], normalized["endMinute"]
            if (start, end) in seen:
                issues.add(here)
            seen.add((start, end))
            if start == end == 0:
                continue
            if start >= end:
                issues.add(here + "/endMinute")
            if start < previous_end:
                issues.add(here + "/startMinute")
            previous_end = end


def _schedule(issues, value, path, lexical):
    if not issues.obj(value, ("weekly", "dateExceptions"), (), path):
        return
    weekly = value.get("weekly")
    days = tuple(str(i) for i in range(1, 8))
    if issues.obj(weekly, days, (), path + "/weekly"):
        for day in days:
            _intervals(issues, weekly.get(day), path + "/weekly/" + day, lexical)
    exceptions = value.get("dateExceptions")
    if type(exceptions) is not dict:
        issues.add(path + "/dateExceptions")
        return
    for key, intervals in exceptions.items():
        if type(key) is not str:
            issues.add(path + "/dateExceptions")
            continue
        here = path + "/dateExceptions/" + pointer(key)
        try:
            if DATE.fullmatch(key) is None:
                raise ValueError("Date metadata spelling")
            # Structural exception-KEY validity only. No clock conversion, timezone,
            # interval selection or detector calendar calculation uses this result.
            date.fromisoformat(key)
        except ValueError:
            issues.add(here)
        _intervals(issues, intervals, here, lexical)


def _membership(issues, declarations):
    cohort_ids = set()
    column_units = {}
    for path, cohort in declarations:
        if type(cohort) is not dict:
            continue
        identity = cohort.get("cohortId")
        if type(identity) is str:
            if identity in cohort_ids:
                issues.add(path + "/cohortId")
            cohort_ids.add(identity)
        members = cohort.get("members")
        if type(members) is not list:
            continue
        member_ids, columns = set(), set()
        for i, member in enumerate(members):
            if type(member) is not dict:
                continue
            here = path + "/members/" + str(i)
            for key, seen in (("memberId", member_ids), ("column", columns)):
                text = member.get(key)
                if type(text) is str:
                    if text in seen:
                        issues.add(here + "/" + key)
                    seen.add(text)
            column = member.get("column")
            if type(column) is str:
                if (
                    column in column_units
                    and type(cohort.get("unit")) is str
                    and column_units[column] != cohort["unit"]
                ):
                    issues.add(here + "/column")
                if type(cohort.get("unit")) is str:
                    column_units[column] = cohort["unit"]


def validate(condition_id, value, lexical=False):
    issues = Issues()
    group = metadata.group(condition_id)
    required = {
        "profileId",
        "conditionId",
        "groupId",
        "equipmentId",
        "identityColumn",
        "reportingTimezone",
        "intendedSamplePeriodSeconds",
        "scopeProvenance",
        "proof",
        "cohorts",
    }
    if group == "economizer":
        required.add("economizerMethod")
    else:
        required.add("optionalTargets")
    optional = {"schedule"} if group == "airside" else set()
    if condition_id == "aircx.air.unoccupied-fan-operation":
        required.add("schedule")
    if not issues.obj(value, required, optional, "/binding"):
        issues.finish()
    for key, expected, code in (
        ("profileId", PROFILE, "unsupported_profile"),
        ("conditionId", condition_id, "condition_group_mismatch"),
        ("groupId", group, "condition_group_mismatch"),
    ):
        if type(value.get(key)) is not str or value[key] != expected:
            issues.add("/binding/" + key, code)
    for key in ("equipmentId", "identityColumn", "reportingTimezone", "scopeProvenance"):
        issues.text(value.get(key), "/binding/" + key)
    sample = number(value.get("intendedSamplePeriodSeconds"), lexical)
    if sample is None or not 0 < sample <= 300:
        issues.add("/binding/intendedSamplePeriodSeconds")
    zone = None
    if type(value.get("reportingTimezone")) is str and value["reportingTimezone"]:
        try:
            zone = tzif.selected(value["reportingTimezone"])
        except Refusal as error:
            issues.add(error.path, error.code)
    declarations = []
    proof = value.get("proof")
    if issues.obj(proof, ("kind", "cohort"), (), "/binding/proof"):
        allowed = ("status-any",) if group == "hot-water" else ("status-any", "mean-speed")
        kind = proof.get("kind")
        if type(kind) is not str:
            issues.add("/binding/proof/kind")
        elif kind not in allowed:
            issues.add("/binding/proof/kind", "unsupported_topology")
        units = (
            ("1",)
            if (type(kind) is str and kind == "status-any") or group == "hot-water"
            else (("%",) if type(kind) is str and kind == "mean-speed" else ("1", "%"))
        )
        _cohort(
            issues, proof.get("cohort"), units, "/binding/proof/cohort", value.get("identityColumn")
        )
        declarations.append(("/binding/proof/cohort", proof.get("cohort")))
    definitions = {"airside": AIR, "hot-water": HW, "economizer": ECON}[group]
    extra = {"outdoorTemperature": "°C"} if group == "hot-water" else {}
    required_roles = set(definitions)
    if condition_id == "aircx.hw.high-loop-pressure":
        required_roles.add("outdoorTemperature")
    cohorts = value.get("cohorts")
    if issues.obj(cohorts, required_roles, set(extra), "/binding/cohorts"):
        for role in sorted(cohorts):
            if role not in definitions and role not in extra:
                continue
            path = "/binding/cohorts/" + pointer(role)
            _cohort(
                issues,
                cohorts[role],
                (definitions.get(role) or extra[role],),
                path,
                value.get("identityColumn"),
            )
            declarations.append((path, cohorts[role]))
    if group != "economizer":
        options = value.get("optionalTargets")
        if issues.obj(options, OPTIONS[group], (), "/binding/optionalTargets"):
            for role in sorted(options):
                if role not in OPTIONS[group]:
                    continue
                entry = options[role]
                path = "/binding/optionalTargets/" + pointer(role)
                if (
                    type(entry) is dict
                    and type(entry.get("kind")) is str
                    and entry["kind"] == "absent"
                ):
                    if issues.obj(entry, ("kind", "reason"), (), path):
                        issues.text(entry.get("reason"), path + "/reason")
                else:
                    _cohort(
                        issues, entry, (OPTIONS[group][role],), path, value.get("identityColumn")
                    )
                    declarations.append((path, entry))
    elif type(value.get("economizerMethod")) is not str:
        issues.add("/binding/economizerMethod")
    elif value["economizerMethod"] not in ("differential-dry-bulb", "fixed-high-limit"):
        issues.add("/binding/economizerMethod", "unsupported_topology")
    if "schedule" in value:
        _schedule(issues, value["schedule"], "/binding/schedule", lexical)
    _membership(issues, declarations)
    issues.finish()
    return value, zone
