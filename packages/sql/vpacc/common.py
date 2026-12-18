"""Params/common/structural phases; deferred conditional values remain unread."""

from .checks import extras, field, literal, object_at
from .definitions import FLAG_ORDER, FLAGS
from .errors import POLICY, Refusal
from .values import nonblank, number


def parameters(value, *, lexical=False):
    if value is None:
        return 0.0
    value = object_at(value, "invalid_parameter", "/params")
    floor = number(value["coverageFloor"], lexical=lexical) if "coverageFloor" in value else 0.0
    if floor is None or not 0 <= floor <= 1:
        raise Refusal("invalid_parameter", "/params/coverageFloor")
    extras(value, ("coverageFloor",), "invalid_parameter", "/params")
    return floor


def common(rule_id, value):
    ic, ib, ca = "invalid_configuration", "invalid_binding", "invalid_calibration"
    path = "/vpaccBinding"
    binding = object_at(value, ic, path)
    field(binding, "policyId", lambda v: literal(v, POLICY), ic, path)
    field(binding, "channel", lambda v: literal(v, rule_id), ic, path)
    hardware = field(binding, "hardwareId", nonblank, ib, path)
    structural = object_at(binding.get("structural"), ic, path + "/structural")
    for key in FLAGS[rule_id]:
        field(structural, key, lambda v: type(v) is bool, ic, path + "/structural")
    for key in FLAG_ORDER:
        if key in structural and type(structural[key]) is not bool:
            raise Refusal(ic, path + "/structural/" + key)
    extras(structural, FLAG_ORDER, ic, path + "/structural")
    encoding = object_at(binding.get("occupancyEncoding"), ic, path + "/occupancyEncoding")
    field(
        encoding,
        "kind",
        lambda v: type(v) is str and v in ("boolean", "numeric-zero-one"),
        ic,
        path + "/occupancyEncoding",
    )
    extras(encoding, ("kind",), ic, path + "/occupancyEncoding")
    for key, code in (("roles", ib), ("calibration", ca)):
        if key not in binding:
            raise Refusal(code, path + "/" + key)
    extras(
        binding,
        (
            "policyId",
            "channel",
            "hardwareId",
            "structural",
            "occupancyEncoding",
            "roles",
            "calibration",
            "temperaturePair",
        ),
        ic,
        path,
    )
    available = all(structural[key] for key in FLAGS[rule_id])
    return binding, hardware, encoding["kind"], available
