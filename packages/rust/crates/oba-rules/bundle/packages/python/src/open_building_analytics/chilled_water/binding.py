"""Physical station/role declarations only; never infer topology or resolved proof."""

from dataclasses import dataclass

from .._chw1_candidate.input import ROLES
from .errors import ChilledWaterError

WHITE_SPACE25 = "\t\n\v\f\r \x85\u00a0\u1680" + "".join(
    chr(code) for code in (*range(0x2000, 0x200B), 0x2028, 0x2029, 0x202F, 0x205F, 0x3000)
)
SOURCE_UNITS = ("DEG_C", "DEG_C", "1", "1", "1", "A", "kW", "L/s", "1")
SI_UNITS = ("K", "K", "1", "1", "1", "A", "W", "m3/s", "1")
EVIDENCE = (
    "siteRef",
    "analysisBoundaryRef",
    "temperatureStationEvidence",
    "waterCircuitEvidence",
    "resolvedProofProvenance",
)


def closed(value, keys, code, path):
    if type(value) is not dict or set(value) != set(keys):
        raise ChilledWaterError(code, path, "Expected exact declared members.")
    return value


def nonblank(value, path, *, identity=False):
    if type(value) is not str or not value.strip(WHITE_SPACE25) or (identity and "\0" in value):
        raise ChilledWaterError("binding", path, "Expected explicit nonblank qualification text.")
    return value


def source_identity(value, path, code="binding"):
    if value is not None and (type(value) is not str or "\0" in value):
        raise ChilledWaterError(code, path, "Expected PostgreSQL text or NULL source identity.")
    return value


@dataclass(frozen=True)
class Binding:
    hardware: str
    source: str | None
    bound: tuple[bool, ...]


def prepare(value, units, path):
    closed(
        value,
        ("hardwareRef", "sourceEquipmentId", "physicalQualification", "roles"),
        "binding",
        path,
    )
    hardware = nonblank(value["hardwareRef"], path + "/hardwareRef", identity=True)
    source = source_identity(value["sourceEquipmentId"], path + "/sourceEquipmentId")
    evidence = closed(
        value["physicalQualification"],
        ("qualificationKind", *EVIDENCE),
        "binding",
        path + "/physicalQualification",
    )
    if evidence["qualificationKind"] not in ("synthetic-hand-fixture", "site-reviewed"):
        raise ChilledWaterError(
            "binding",
            path + "/physicalQualification/qualificationKind",
            "Unknown qualification kind.",
        )
    for name in EVIDENCE:
        nonblank(evidence[name], path + "/physicalQualification/" + name)
    roles = closed(value["roles"], ROLES, "binding", path + "/roles")
    flags = []
    for i, (role, unit) in enumerate(
        zip(ROLES, SI_UNITS if units == "canonical-si-v1" else SOURCE_UNITS, strict=True)
    ):
        location = path + "/roles/" + role
        record = closed(roles[role], ("column", "unit"), "binding", location)
        if record["unit"] != unit or type(record["unit"]) is not str:
            raise ChilledWaterError(
                "binding", location + "/unit", "Unit differs from explicit request context."
            )
        if record["column"] == role and type(record["column"]) is str:
            flags.append(True)
        elif i >= 2 and record["column"] is None:
            flags.append(False)
        else:
            raise ChilledWaterError(
                "binding",
                location + "/column",
                "Expected exact role column or optional explicit unbound.",
            )
    return Binding(hardware, source, tuple(flags))
