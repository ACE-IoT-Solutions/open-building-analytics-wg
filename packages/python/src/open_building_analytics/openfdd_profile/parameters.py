"""Explicit-key SI transport and original literal parameter precedence, without SQL."""

from dataclasses import dataclass
from math import ceil
from typing import Any
from ._codec import CodecError, PgNumeric, SqlLiteral, confirmation_wire, flow_wire
from ._codec.literals import finite_number
from .binding import registry


@dataclass(frozen=True)
class Parameters:
    wire: dict[str, float]
    explicit: frozenset[str]
    confirmation: SqlLiteral
    mode_rows: int
    startup_rows: int
    poll_seconds: float
    effective_confirmation_seconds: float
    fixed_constants: dict[str, float]


def resolve(profile: dict[str, Any], overrides: dict[str, object] | None) -> Parameters:
    if overrides is None:
        overrides = {}
    if not isinstance(overrides, dict):
        raise CodecError("invalid_parameter", "Expected numerical override object", "/params")
    metadata = profile["parameters"]
    wire = {
        p["wireKey"]: float(p["source"]["default"])
        for p in metadata.values()
        if p["wireKey"] != "poll_seconds argument"
    }
    poll = float(metadata["pollSeconds"]["canonicalDefault"])
    for key, value in overrides.items():
        if key not in metadata:
            raise CodecError(
                "invalid_parameter", "Unknown source-profile parameter", "/params/" + str(key)
            )
        p = metadata[key]
        try:
            number = finite_number(value)
            if not p["canonicalMin"] <= number <= p["canonicalMax"]:
                raise CodecError("invalid_parameter", "Parameter outside canonical bounds")
            if key == "pollSeconds":
                poll = number
                continue
            if p["adapter"] == "multiply1000":
                number = flow_wire(number)
            elif p["adapter"] == "divide60":
                number = confirmation_wire(number).minutes
            if not p["source"]["min"] <= number <= p["source"]["max"]:
                raise CodecError(
                    "invalid_parameter", "Converted value outside original wire bounds"
                )
            wire[p["wireKey"]] = number
        except CodecError as failure:
            raise CodecError("invalid_parameter", str(failure), "/params/" + key) from failure
    explicit = frozenset(metadata[key]["wireKey"] for key in overrides)
    if "mix_tol" in explicit:
        for key in [
            "eps_mat",
            "eps_oat",
            "eps_rat",
            "eps_sat",
            "eps_ccet",
            "eps_cclt",
            "eps_hcet",
            "eps_hclt",
        ]:
            if key not in explicit:
                wire[key] = wire["mix_tol"]
    if "supply_tol" in explicit and "eps_sat" not in explicit:
        wire["eps_sat"] = wire["supply_tol"]
    defaults = {**registry()["runtimeDefaults"], **profile["internalConstants"]}
    mode_minutes = max(defaults.get("MODE_DELAY_MIN", 0), defaults.get("STARTUP_DELAY_MIN", 0))
    effective_seconds = wire["confirm_min"] * 60.0
    return Parameters(
        wire,
        explicit,
        SqlLiteral.from_float(effective_seconds),
        max(1, ceil(mode_minutes * 60.0 / poll)),
        max(1, ceil(defaults.get("STARTUP_DELAY_MIN", 0) * 60.0 / poll)),
        poll,
        effective_seconds,
        dict(profile["internalConstants"]),
    )


def fan_speed_threshold(parameters: Parameters) -> float:
    # The original 100.0 literal makes this parameter-only subtraction NUMERIC.
    return (
        PgNumeric.from_text("100.0")
        .sub(SqlLiteral.from_float(parameters.wire["eps_vfd_spd"]).numeric)
        .to_float8()
    )
