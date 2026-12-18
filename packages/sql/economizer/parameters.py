"""ECON canonical parameter priority; arithmetic remains in native parameter stages."""

import struct

from ..source_transport.json_values import TransportError, finite_number, pointer


class ParameterError(ValueError):
    def __init__(self, path):
        self.code, self.path = "invalid_parameter", path
        super().__init__(self.code)


def _wire_rounds_zero(seconds):
    # Nonnegative finite input. Small subnormal n*2^-1074 divided by60 rounds to0
    # iff n<=30: exact half-minsub at n30 rounds to even0. No host division here.
    bits = int.from_bytes(struct.pack(">d", seconds), "big") & ((1 << 63) - 1)
    return 0 < bits <= 30


def parameters(supplied, definitions, *, lexical=False):
    """definitions is authenticated canonical-seconds profile metadata in source order."""
    if supplied is None:
        supplied = {}
    if type(supplied) is not dict:
        raise ParameterError("/params")
    for name in supplied:
        if name not in definitions and name != "require_operational_gate":
            raise ParameterError("/params/" + pointer(name))
    result = {}
    for name, entry in definitions.items():
        if name in supplied:
            raw, owns_lexical = supplied[name], lexical
        elif name == "require_run_proof" and "require_operational_gate" in supplied:
            raw, owns_lexical = supplied["require_operational_gate"], lexical
        else:
            raw, owns_lexical = entry["default"], False
        try:
            value = finite_number(raw, lexical=owns_lexical, typed_domain="econ")
        except TransportError as error:
            raise ParameterError("/params/" + name) from error
        if not entry["min"] <= value <= entry["max"]:
            raise ParameterError("/params/" + name)
        result[name] = value
    # This source wire refusal precedes binding/history. Native staging separately
    # records actual division and multiplication bits after the full admission gate.
    if _wire_rounds_zero(result["confirmationSeconds"]):
        raise ParameterError("/params/confirmationSeconds")
    return result
