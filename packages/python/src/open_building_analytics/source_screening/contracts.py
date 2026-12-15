"""Fixed six-rule candidate bindings; no family registration or capability claim."""

from collections.abc import Mapping
from pathlib import Path
from typing import Any
import json
import math
from ..openfdd_profile._codec import CodecError, SqlLiteral, confirmation_wire
from ..openfdd_profile._codec.literals import finite_number

PROFILE = "openfdd-ahu-screening-postgres-16b34032-v1"
_NAMES = ("ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1")


class ScreeningError(ValueError):
    def __init__(self, code: str, message: str, path: str = "", sqlstate: str | None = None):
        self.code, self.path, self.sqlstate = code, path, sqlstate
        super().__init__(message)


def pointer(prefix: str, key: object) -> str:
    """Escape a configuration key as one JSON Pointer reference token."""
    return prefix + "/" + str(key).replace("~", "~0").replace("/", "~1")


def definition(rule_id: str) -> dict[str, Any]:
    if not isinstance(rule_id, str) or rule_id not in {"openfdd." + n for n in _NAMES}:
        raise ScreeningError("unknown_rule", "Unknown fixed source-screening rule", "/ruleId")
    return json.loads((Path(__file__).parent / "_bindings" / f"{rule_id[8:]}.json").read_text())


def parameters(rule: dict, overrides: object) -> tuple[dict[str, float], SqlLiteral, int]:
    if overrides is None:
        overrides = {}
    if not isinstance(overrides, Mapping):
        raise ScreeningError("invalid_parameter", "Expected a parameter mapping", "/params")
    declared = {entry["name"]: entry for entry in rule["parameters"]}
    for name in overrides:
        if name not in declared:
            raise ScreeningError(
                "invalid_parameter", "Unknown canonical parameter", pointer("/params", name)
            )
    selected: dict[str, float] = {}
    for name, entry in declared.items():
        try:
            value = finite_number(overrides.get(name, entry["default"]))
        except CodecError as error:
            raise ScreeningError("invalid_parameter", str(error), "/params/" + name) from error
        if not entry["min"] <= value <= entry["max"]:
            raise ScreeningError(
                "invalid_parameter", "Parameter is outside declared bounds", "/params/" + name
            )
        selected[name] = value
    # One-way canonical seconds -> source minutes -> original rendered seconds.
    try:
        literal = confirmation_wire(selected["confirmationSeconds"]).literal
    except CodecError as error:
        raise ScreeningError(
            "invalid_parameter", str(error), "/params/confirmationSeconds"
        ) from error
    startup_rows = max(1, math.ceil((10 * 60) / selected["pollSeconds"]))
    return selected, literal, startup_rows


def binding(rule: dict, value: object) -> dict[str, Any]:
    fields = {"equipmentId", "sourceRoleColumns", "resolvedProofProvenance"}
    if not isinstance(value, Mapping) or set(value) != fields:
        raise ScreeningError(
            "invalid_binding", "Expected the exact explicit screening binding", "/screeningBinding"
        )
    for name in ("equipmentId", "resolvedProofProvenance"):
        if not isinstance(value[name], str) or not value[name].strip():
            raise ScreeningError(
                "invalid_binding",
                "Expected a nonempty explicit binding",
                "/screeningBinding/" + name,
            )
    mapping = value["sourceRoleColumns"]
    required = {r["name"] for r in rule["roles"]["required"]}
    allowed = required | {r["name"] for r in rule["roles"]["optional"]}
    if (
        not isinstance(mapping, Mapping)
        or not required <= set(mapping) <= allowed
        or any(
            not isinstance(k, str) or not isinstance(v, str) or k != v for k, v in mapping.items()
        )
    ):
        raise ScreeningError(
            "invalid_binding",
            "Required roles need distinct declared identity bindings",
            "/screeningBinding/sourceRoleColumns",
        )
    return {
        "equipmentId": value["equipmentId"],
        "sourceRoleColumns": dict(mapping),
        "resolvedProofProvenance": value["resolvedProofProvenance"],
    }
