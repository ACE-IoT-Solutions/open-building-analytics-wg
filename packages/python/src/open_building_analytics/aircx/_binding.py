"""Handwritten static commissioned binding admission for the private candidate."""

from datetime import date
import math
from typing import TypeGuard
from zoneinfo import ZoneInfo

from ._errors import Refusal, pointer
from ._clock import pinned_zone

PROFILE = "oba-aircx-pnnl27338-corrected-v1"
AIR = (
    "low-sat",
    "high-sat",
    "no-sat-target-reset",
    "unoccupied-fan-operation",
    "low-duct-pressure",
    "high-duct-pressure",
    "no-pressure-target-reset",
)
ECON = (
    "temperature-sensor-inconsistency",
    "insufficient-economizing",
    "unnecessary-economizing",
    "excess-outdoor-intake",
    "insufficient-outdoor-intake",
)
HW = (
    "high-loop-pressure",
    "no-loop-pressure-target-reset",
    "high-supply-water-temperature",
    "no-supply-water-target-reset",
    "low-water-delta-t",
)
GROUPS = {
    **{f"aircx.air.{leaf}": "airside" for leaf in AIR},
    **{f"aircx.econ.{leaf}": "economizer" for leaf in ECON},
    **{f"aircx.hw.{leaf}": "hot-water" for leaf in HW},
}


def finite(value: object) -> TypeGuard[int | float]:
    try:
        return (
            isinstance(value, (float, int)) and not isinstance(value, bool) and math.isfinite(value)
        )
    except OverflowError:
        return False


class BindingCheck:
    def __init__(self):
        self.errors: list[tuple[str, str]] = []

    def reject(self, path: str, code: str = "invalid_configuration") -> None:
        self.errors.append((path, code))

    def shape(self, obj: object, required: set[str], optional: set[str], path: str) -> bool:
        if not isinstance(obj, dict):
            self.reject(path)
            return False
        for key in set(obj) - required - optional:
            self.reject(f"{path}/{pointer(str(key))}")
        for key in required - set(obj):
            self.reject(f"{path}/{key}")
        return True

    def text(self, obj: dict, key: str, path: str) -> None:
        if not isinstance(obj.get(key), str) or not obj.get(key):
            self.reject(f"{path}/{key}")

    def cohort(self, obj: object, unit: str, path: str, identity: str) -> None:
        if not self.shape(obj, {"cohortId", "unit", "members", "scopeProvenance"}, set(), path):
            return
        assert isinstance(obj, dict)
        for key in ("cohortId", "scopeProvenance"):
            self.text(obj, key, path)
        if obj.get("unit") != unit:
            self.reject(f"{path}/unit")
        members = obj.get("members")
        if not isinstance(members, list) or not members:
            self.reject(f"{path}/members")
            return
        for index, member in enumerate(members):
            here = f"{path}/members/{index}"
            if not self.shape(
                member, {"memberId", "equipmentId", "column", "provenance"}, set(), here
            ):
                continue
            for key in ("memberId", "equipmentId", "column", "provenance"):
                self.text(member, key, here)
            if member.get("column") == identity:
                self.reject(f"{here}/column")

    def intervals(self, intervals: object, path: str) -> None:
        if not isinstance(intervals, list):
            self.reject(path)
            return
        previous_end = -1
        seen = set()
        for index, interval in enumerate(intervals):
            here = f"{path}/{index}"
            if not self.shape(interval, {"startMinute", "endMinute"}, set(), here):
                continue
            start, end = interval.get("startMinute"), interval.get("endMinute")
            normalized = {}
            for key, value, upper in (("startMinute", start, 1439), ("endMinute", end, 1440)):
                if not finite(value) or not float(value).is_integer() or not 0 <= value <= upper:
                    self.reject(f"{here}/{key}")
                else:
                    normalized[key] = int(value)
                    interval[key] = int(value)
            if len(normalized) == 2:
                start, end = normalized["startMinute"], normalized["endMinute"]
                pair = (start, end)
                if pair in seen:
                    self.reject(here)
                seen.add(pair)
                if start == end == 0:
                    continue
                if start >= end:
                    self.reject(f"{here}/endMinute")
                if start < previous_end:
                    self.reject(f"{here}/startMinute")
                previous_end = end

    def schedule(self, obj: object, path: str) -> None:
        if not self.shape(obj, {"weekly", "dateExceptions"}, set(), path):
            return
        assert isinstance(obj, dict)
        weekly = obj.get("weekly")
        weekdays = set("1234567")
        if self.shape(weekly, weekdays, set(), f"{path}/weekly"):
            assert isinstance(weekly, dict)
            for key in sorted(weekdays & set(weekly)):
                self.intervals(weekly[key], f"{path}/weekly/{key}")
        exceptions = obj.get("dateExceptions")
        if not isinstance(exceptions, dict):
            self.reject(f"{path}/dateExceptions")
        else:
            for key, intervals in exceptions.items():
                here = f"{path}/dateExceptions/{pointer(str(key))}"
                try:
                    if not isinstance(key, str) or date.fromisoformat(key).isoformat() != key:
                        self.reject(here)
                except ValueError:
                    self.reject(here)
                self.intervals(intervals, here)


def admit_binding(condition: object, binding: object) -> tuple[dict, ZoneInfo]:
    if not isinstance(condition, str) or condition not in GROUPS:
        raise Refusal("unsupported_profile", "/conditionId")
    if not isinstance(binding, dict):
        raise Refusal("invalid_configuration", "/binding")
    if binding.get("profileId") != PROFILE:
        raise Refusal("unsupported_profile", "/binding/profileId")
    if binding.get("conditionId") != condition:
        raise Refusal("condition_group_mismatch", "/binding/conditionId")
    if binding.get("groupId") != GROUPS[condition]:
        raise Refusal("condition_group_mismatch", "/binding/groupId")
    check = BindingCheck()
    base = {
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
    group = GROUPS[condition]
    required = base | ({"economizerMethod"} if group == "economizer" else {"optionalTargets"})
    optional = {"schedule"} if group == "airside" else set()
    if condition.endswith("unoccupied-fan-operation"):
        required.add("schedule")
    if not check.shape(binding, required, optional, "/binding"):
        raise Refusal("invalid_configuration", "/binding")
    if binding.get("profileId") != PROFILE:
        check.reject("/binding/profileId", "unsupported_profile")
    if binding.get("conditionId") != condition:
        check.reject("/binding/conditionId", "condition_group_mismatch")
    if binding.get("groupId") != group:
        check.reject("/binding/groupId", "condition_group_mismatch")
    for key in ("equipmentId", "identityColumn", "reportingTimezone", "scopeProvenance"):
        check.text(binding, key, "/binding")
    period = binding.get("intendedSamplePeriodSeconds")
    if not finite(period) or not 0 < period <= 300:
        check.reject("/binding/intendedSamplePeriodSeconds")
    try:
        zone = pinned_zone(binding.get("reportingTimezone", ""))
    except (FileNotFoundError, ValueError, TypeError, IsADirectoryError):
        check.reject("/binding/reportingTimezone", "unsupported_clock")
        zone = pinned_zone("UTC")
    identity = binding.get("identityColumn", "")
    proof = binding.get("proof")
    if check.shape(proof, {"kind", "cohort"}, set(), "/binding/proof"):
        assert isinstance(proof, dict)
        kinds = {"status-any"} if group == "hot-water" else {"status-any", "mean-speed"}
        kind = proof.get("kind")
        if not isinstance(kind, str):
            check.reject("/binding/proof/kind")
        else:
            if kind not in kinds:
                check.reject("/binding/proof/kind", "unsupported_topology")
            check.cohort(
                proof.get("cohort"),
                "1" if kind == "status-any" else "%",
                "/binding/proof/cohort",
                identity,
            )
    roles = {
        "airside": {
            "supplyTemperature": "°C",
            "ductPressure": "Pa",
            "zoneDampers": "%",
            "zoneReheat": "%",
        },
        "economizer": {
            "outdoorTemperature": "°C",
            "returnTemperature": "°C",
            "mixedTemperature": "°C",
            "coolingCommand": "%",
            "outdoorDamperCommand": "%",
        },
        "hot-water": {
            "loopPressure": "Pa",
            "supplyWaterTemperature": "°C",
            "returnWaterTemperature": "°C",
            "pumpCommands": "%",
        },
    }[group]
    extra = {"outdoorTemperature"} if group == "hot-water" else set()
    if condition.endswith("high-loop-pressure"):
        roles = {**roles, "outdoorTemperature": "°C"}
    cohorts = binding.get("cohorts")
    if check.shape(cohorts, set(roles), extra, "/binding/cohorts"):
        assert isinstance(cohorts, dict)
        for role, obj in cohorts.items():
            check.cohort(obj, roles.get(role, "°C"), f"/binding/cohorts/{pointer(role)}", identity)
    if group == "economizer":
        method = binding.get("economizerMethod")
        if not isinstance(method, str):
            check.reject("/binding/economizerMethod")
        elif method not in {"differential-dry-bulb", "fixed-high-limit"}:
            check.reject("/binding/economizerMethod", "unsupported_topology")
    else:
        targets = (
            {"supplyTemperatureTarget": "°C", "ductPressureTarget": "Pa"}
            if group == "airside"
            else {"loopPressureTarget": "Pa", "supplyWaterTemperatureTarget": "°C"}
        )
        options = binding.get("optionalTargets")
        if check.shape(options, set(targets), set(), "/binding/optionalTargets"):
            assert isinstance(options, dict)
            for key, obj in options.items():
                here = f"/binding/optionalTargets/{pointer(key)}"
                if isinstance(obj, dict) and obj.get("kind") == "absent":
                    if check.shape(obj, {"kind", "reason"}, set(), here):
                        check.text(obj, "reason", here)
                else:
                    check.cohort(obj, targets.get(key, ""), here, identity)
    if "schedule" in binding:
        check.schedule(binding["schedule"], "/binding/schedule")
    proof_obj = binding.get("proof")
    declarations = [
        ("/binding/proof/cohort", proof_obj.get("cohort") if isinstance(proof_obj, dict) else None)
    ]
    if isinstance(cohorts, dict):
        declarations.extend(
            (f"/binding/cohorts/{pointer(key)}", cohorts[key]) for key in sorted(cohorts)
        )
    options = binding.get("optionalTargets", {})
    if isinstance(options, dict):
        declarations.extend(
            (f"/binding/optionalTargets/{pointer(key)}", options[key])
            for key in sorted(options)
            if isinstance(options[key], dict) and options[key].get("kind") != "absent"
        )
    cohort_ids, column_units = set(), {}
    for path, obj in declarations:
        if not isinstance(obj, dict):
            continue
        cohort_id = obj.get("cohortId")
        if isinstance(cohort_id, str):
            if cohort_id in cohort_ids:
                check.reject(f"{path}/cohortId")
            cohort_ids.add(cohort_id)
        member_ids, columns = set(), set()
        members = obj.get("members", [])
        if not isinstance(members, list):
            continue
        for index, member in enumerate(members):
            if not isinstance(member, dict):
                continue
            here = f"{path}/members/{index}"
            for key, seen in (("memberId", member_ids), ("column", columns)):
                value = member.get(key)
                if isinstance(value, str):
                    if value in seen:
                        check.reject(f"{here}/{key}")
                    seen.add(value)
            column = member.get("column")
            if isinstance(column, str):
                if column in column_units and column_units[column] != obj.get("unit"):
                    check.reject(f"{here}/column")
                column_units[column] = obj.get("unit")
    if check.errors:
        path, code = min(check.errors)
        raise Refusal(code, path)
    return binding, zone
