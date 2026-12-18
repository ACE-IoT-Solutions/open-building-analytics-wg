"""Explicit caller binding qualification; no model discovery, point lookup or DB work."""

from dataclasses import dataclass

from ..source_transport.json_values import pointer
from .meaningfulness import meaningful

PATH = "/economizerBinding"


class BindingError(ValueError):
    def __init__(self, path):
        self.code, self.path = "invalid_binding", path
        super().__init__(self.code)


@dataclass(frozen=True)
class Binding:
    equipment: str
    roles: dict


def _exact(value, names, path):
    if type(value) is not dict or set(value) != set(names):
        raise BindingError(path)


def admit(rule_number, config, value, weather):
    fields = {"equipmentId", "sourceRoleColumns", "resolvedProofProvenance"}
    if rule_number in (3, 6):
        fields.add("weatherAssociation")
    elif weather is not None:
        raise BindingError("/weather")
    if rule_number == 5:
        fields.add("preheatCoilBinding")
    _exact(value, fields, PATH)
    equipment = value["equipmentId"]
    if not meaningful(equipment):
        raise BindingError(PATH + "/equipmentId")
    proof = value["resolvedProofProvenance"]
    _exact(proof, ("role", "basis"), PATH + "/resolvedProofProvenance")
    if (
        type(proof["role"]) is not str
        or proof["role"] != "operating_status"
        or not meaningful(proof["basis"])
    ):
        raise BindingError(PATH + "/resolvedProofProvenance")
    if rule_number in (3, 6):
        association = value["weatherAssociation"]
        where = PATH + "/weatherAssociation"
        _exact(association, ("siteId", "historyEquipmentId", "source"), where)
        if (
            not all(meaningful(item) for item in association.values())
            or association["historyEquipmentId"] != equipment
        ):
            raise BindingError(where)
    if rule_number == 5:
        coil = value["preheatCoilBinding"]
        where = PATH + "/preheatCoilBinding"
        _exact(
            coil,
            (
                "coilId",
                "heatingCommandRole",
                "leavingAirTemperatureRole",
                "sameCoil",
                "evidenceRef",
            ),
            where,
        )
        if (
            not meaningful(coil["coilId"])
            or not meaningful(coil["evidenceRef"])
            or coil["sameCoil"] is not True
            or type(coil["heatingCommandRole"]) is not str
            or coil["heatingCommandRole"] != "heating_valve_position_command"
            or type(coil["leavingAirTemperatureRole"]) is not str
            or coil["leavingAirTemperatureRole"] != "preheat_heating_coil_outlet_air_temperature"
        ):
            raise BindingError(where)
    roles = value["sourceRoleColumns"]
    if type(roles) is not dict:
        raise BindingError(PATH + "/sourceRoleColumns")
    required = [r["name"] for r in config["roles"]["required"]]
    allowed = set(required) | {r["name"] for r in config["roles"]["optional"]}
    for role, column in roles.items():
        if role not in allowed or type(column) is not str or column != role:
            raise BindingError(PATH + "/sourceRoleColumns/" + pointer(role))
    for role in required:
        if role not in roles:
            raise BindingError(PATH + "/sourceRoleColumns/" + pointer(role))
    return Binding(equipment, dict(roles))
