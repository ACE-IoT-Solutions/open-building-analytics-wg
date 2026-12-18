"""Exact public clocks, physical binding ledger and typed SI/source measurements."""

from dataclasses import dataclass
from typing import Any

from ..openfdd_profile._codec import CodecError, parse_utc_microseconds
from .errors import PROFILE, CondenserWaterError
from .parameters import closed
from .units import ROLES, convert, unit

SPACE = (
    frozenset(range(9, 14))
    | {32, 133, 160, 5760, 8232, 8233, 8239, 8287, 12288}
    | frozenset(range(8192, 8203))
)
WEATHER = frozenset(role for role in ROLES if role.startswith("weather_service_"))


@dataclass(frozen=True)
class History:
    equipment: str
    stamps: list[str]
    ticks: list[int]
    columns: dict[str, list[float | None]]
    weather_ticks: list[int]
    weather: dict[str, list[float | None]]
    binding_resolved: bool


def text(value: Any, path: str) -> str:
    if type(value) is not str or not value or all(ord(char) in SPACE for char in value):
        raise CondenserWaterError(
            "binding", path, "Nonblank Unicode physical identity/evidence required."
        )
    return value


def clocks(value: Any, path: str) -> tuple[list[str], list[int]]:
    if type(value) is not list:
        raise CondenserWaterError("clock", path, "Expected UTC clock array.")
    ticks = []
    for index, token in enumerate(value):
        try:
            if type(token) is not str:
                raise ValueError("Clock token must be string")
            tick = parse_utc_microseconds(token)
            if ticks and tick <= ticks[-1]:
                raise ValueError("Clock must increase uniquely")
        except (CodecError, ValueError) as error:
            raise CondenserWaterError(
                "clock", f"{path}/{index}", "Expected strictly increasing exact UTC clock."
            ) from error
        ticks.append(tick)
    return value, ticks


def binding(value: Any, canonical: bool) -> tuple[str, bool, dict[str, Any]]:
    value = closed(
        value,
        {
            "equipmentId",
            "analysisBoundaryRef",
            "sourceEquipmentType",
            "resolvedProofBinding",
            "roles",
        },
        "binding",
        "/binding",
    )
    equipment = text(value["equipmentId"], "/binding/equipmentId")
    text(value["analysisBoundaryRef"], "/binding/analysisBoundaryRef")
    if value["sourceEquipmentType"] != "CHILLER":
        raise CondenserWaterError(
            "binding", "/binding/sourceEquipmentType", "Fixed source analysis context is CHILLER."
        )
    proof = closed(
        value["resolvedProofBinding"],
        {"resolved", "evidenceRef"},
        "binding",
        "/binding/resolvedProofBinding",
    )
    if type(proof["resolved"]) is not bool:
        raise CondenserWaterError(
            "binding",
            "/binding/resolvedProofBinding/resolved",
            "Expected explicit binding-resolution flag.",
        )
    text(proof["evidenceRef"], "/binding/resolvedProofBinding/evidenceRef")
    roles = value["roles"]
    if type(roles) is not dict or any(role not in ROLES for role in roles):
        raise CondenserWaterError(
            "binding", "/binding/roles", "Expected exact named source-role bindings."
        )
    for role in sorted(roles):
        path = "/binding/roles/" + role
        item = closed(
            roles[role],
            {"pointId", "equipmentId", "relationship", "valueUnit", "observedUnit", "evidenceRef"},
            "binding",
            path,
        )
        for name in ("pointId", "equipmentId", "observedUnit", "evidenceRef"):
            text(item[name], path + "/" + name)
        if item["relationship"] not in ("this-equipment", "feeding-equipment", "external-weather"):
            raise CondenserWaterError(
                "binding", path + "/relationship", "Unknown explicit physical relationship."
            )
        if item["relationship"] == "this-equipment" and item["equipmentId"] != equipment:
            raise CondenserWaterError(
                "binding", path + "/equipmentId", "Own-point identity differs from bound equipment."
            )
        expected_unit = unit(role, canonical)
        if expected_unit is None:
            text(item["valueUnit"], path + "/valueUnit")
            if canonical:
                raise CondenserWaterError(
                    "unit_conversion",
                    path + "/valueUnit",
                    "No reviewed canonical quantity/unit for this source-only channel.",
                )
        if expected_unit is not None and item["valueUnit"] != expected_unit:
            raise CondenserWaterError(
                "binding",
                path + "/valueUnit",
                "Column unit differs from declared SI/source context.",
            )
    return equipment, proof["resolved"], roles


def cells(
    value: Any,
    count: int,
    canonical: bool,
    roles: dict[str, Any],
    path: str,
    *,
    weather: bool = False,
) -> dict[str, list[float | None]]:
    allowed = WEATHER if weather else ROLES
    if type(value) is not dict or any(role not in allowed for role in value):
        raise CondenserWaterError("columns", path, "Unknown measurement role.")
    result = {}
    for role in sorted(value):
        if role not in roles:
            raise CondenserWaterError(
                "binding", "/binding/roles/" + role, "Measurement has no physical binding."
            )
        items = value[role]
        if type(items) is not list or len(items) != count:
            raise CondenserWaterError(
                "columns", path + "/" + role, "Column length differs from its clock."
            )
        result[role] = [
            convert(role, item, canonical, f"{path}/{role}/{index}")
            for index, item in enumerate(items)
        ]
    return result


def prepare(root: Any, selector: str) -> History:
    root = closed(
        root,
        {
            "profileId",
            "ruleId",
            "adapter",
            "units",
            "binding",
            "parameterization",
            "timestampUtc",
            "columns",
            "weather",
        },
        "request_shape",
        "",
    )
    if (
        root["profileId"] != PROFILE
        or root["ruleId"] != selector
        or root["adapter"] != "bound-series-v1"
    ):
        raise CondenserWaterError(
            "request_shape", "", "Request identity/adapter differs from fixed selected profile."
        )
    if root["units"] not in ("canonical-si-v1", "source-units-v1"):
        raise CondenserWaterError(
            "request_shape", "/units", "Expected explicit source/SI unit context."
        )
    wx = root["weather"]
    if wx is not None:
        wx = closed(wx, {"timestampUtc", "columns"}, "request_shape", "/weather")
    canonical = root["units"] == "canonical-si-v1"
    equipment, resolved, roles = binding(root["binding"], canonical)
    # Binding access precedes clock/value access, even in multi-error requests.
    for supplied in (root["columns"], {} if wx is None else wx["columns"]):
        if type(supplied) is dict:
            for role in sorted(supplied):
                if role in ROLES and role not in roles:
                    raise CondenserWaterError(
                        "binding", "/binding/roles/" + role, "Measurement has no physical binding."
                    )
    stamps, ticks = clocks(root["timestampUtc"], "/timestampUtc")
    if wx is None:
        wx_ticks, wx_columns = [], {}
    else:
        _, wx_ticks = clocks(wx["timestampUtc"], "/weather/timestampUtc")
        wx_columns = cells(
            wx["columns"], len(wx_ticks), canonical, roles, "/weather/columns", weather=True
        )
    columns = cells(root["columns"], len(ticks), canonical, roles, "/columns")
    return History(equipment, stamps, ticks, columns, wx_ticks, wx_columns, resolved)
