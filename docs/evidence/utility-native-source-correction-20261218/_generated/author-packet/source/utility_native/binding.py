"""Settled plain metadata binding only; clock/scalar/JSON/CSV codecs stay unowned."""

from dataclasses import dataclass
from .model import Scope


@dataclass(frozen=True)
class BindingObligation:
    path: str
    detail: str


@dataclass(frozen=True)
class Metadata:
    rule_id: str
    scope: Scope
    bindings: dict[str, dict[str, str]]
    threshold: int | float


def prepare_metadata(rule_id, equipment_id, equipment_kind, bindings, parameters=None):
    if type(rule_id) is not str or rule_id not in {
        "openfdd.util-interval",
        "openfdd.util-monthly",
    }:
        return BindingObligation("/ruleId", "Unknown canonical utility identity")
    if type(equipment_id) is not str or not equipment_id:
        return BindingObligation("/equipmentId", "Expected explicit nonempty scope identity")
    if type(equipment_kind) is not str or equipment_kind not in {"meter", "ahu", "heatpump"}:
        return BindingObligation("/equipmentKind", "Outside the existing equipment profile")
    if type(bindings) is not dict:
        return BindingObligation("/bindings", "Expected role binding object")
    units = {"electric_energy": "J", "electric_power": "W"}
    for role, item in bindings.items():
        if role not in units or type(item) is not dict:
            return BindingObligation("/bindings", "Unknown/malformed role binding")
        if set(item) != {"column", "unit"} or type(item["column"]) is not str:
            return BindingObligation("/bindings", "Expected column and SI unit")
        if item["unit"] != units[role]:
            return BindingObligation("/bindings", "Quantity unit differs")
    values = {} if parameters is None else parameters
    key = "maeJ" if rule_id.endswith("interval") else "deviationPercent"
    default, lower, upper = (
        (18000000.0, 1800000.0, 360000000.0) if key == "maeJ" else (10.0, 2.0, 50.0)
    )
    if type(values) is not dict or set(values) - {key}:
        return BindingObligation("/parameters", "Unknown utility parameter")
    threshold = values.get(key, default)
    if type(threshold) not in {int, float} or not lower <= threshold <= upper:
        return BindingObligation("/parameters/" + key, "Outside existing Source tuner range")
    return Metadata(rule_id, Scope(equipment_id, equipment_kind), bindings, threshold)


def row_identity(row, scope: Scope, pointer: str):
    # No silent row selection/grouping or normalization of Unicode/NUL identities.
    if type(row) is not dict or row.get("equipmentId") != scope.equipment_id:
        return BindingObligation(pointer + "/equipmentId", "Row differs from selected scope")
    return None
