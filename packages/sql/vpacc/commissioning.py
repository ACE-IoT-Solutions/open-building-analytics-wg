"""Available-channel thermal-path, role and numerical commissioning admission."""

from .checks import extras, field, literal, object_at
from .errors import Refusal, pointer
from .values import nonblank, number


def roles(binding, definition):
    ib = "invalid_binding"
    if definition["channel"] == "vpacc.reheat-differential":
        path = "/vpaccBinding/temperaturePair"
        pair = object_at(binding.get("temperaturePair"), ib, path)
        kind = field(
            pair,
            "kind",
            lambda v: type(v) is str
            and v in ("own-reheat-path", "qualified-serving-AHU-approximation"),
            ib,
            path,
        )
        field(pair, "description", nonblank, ib, path)
        field(
            pair,
            "servingAhuId",
            lambda v: (v is None or type(v) is str)
            and (kind != "qualified-serving-AHU-approximation" or nonblank(v)),
            ib,
            path,
        )
        extras(pair, ("kind", "description", "servingAhuId"), ib, path)
    path = "/vpaccBinding/roles"
    value = object_at(binding["roles"], ib, path)
    for key in definition["roles"]:
        if key not in value:
            raise Refusal(ib, pointer(path, key))
    extras(value, definition["roles"], ib, path)
    for key, column in definition["roles"].items():
        target = pointer(path, key)
        item = object_at(value[key], ib, target)
        field(item, "unit", lambda v: literal(v, definition["roleUnits"][key]), ib, target)
        field(item, "column", lambda v: literal(v, column), ib, target)
        extras(item, ("unit", "column"), ib, target)


def calibration(binding, definition, hardware, *, lexical=False):
    code, path = "invalid_calibration", "/vpaccBinding/calibration"
    value = object_at(binding["calibration"], code, path)
    identities = dict(
        hardwareId=hardware,
        channel=definition["channel"],
        errorDefinition=definition["errorDefinition"],
        quantity=definition["quantity"],
        unit=definition["errorUnit"],
    )
    for key, expected in identities.items():
        field(value, key, lambda v: literal(v, expected), code, path)
    field(value, "cadenceSeconds", lambda v: number(v, lexical=lexical) == 60, code, path)
    converted = {}
    for key in ("mu", "sigma", "kPlus", "kMinus", "hPlus", "hMinus"):
        current = number(value.get(key), lexical=lexical)
        if (
            current is None
            or (key in ("sigma", "hPlus", "hMinus") and current <= 0)
            or (key in ("kPlus", "kMinus") and current < 0)
        ):
            raise Refusal(code, path + "/" + key)
        converted[key] = current
    target = path + "/provenance"
    provenance = object_at(value.get("provenance"), code, target)
    field(
        provenance,
        "kind",
        lambda v: type(v) is str and v in ("educational-hand-fixture", "commissioned"),
        code,
        target,
    )
    for key in ("trainingInterval", "estimator"):
        field(provenance, key, nonblank, code, target)
    extras(provenance, ("kind", "trainingInterval", "estimator"), code, target)
    extras(value, (*identities, "cadenceSeconds", *converted, "provenance"), code, path)
    return converted
