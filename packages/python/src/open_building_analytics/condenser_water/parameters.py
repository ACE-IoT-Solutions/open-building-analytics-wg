"""Declared parameter adapters preserving original numeric aliases and source order."""

from typing import Any

from .._cw3_primary_candidate import parameters as source
from .errors import CondenserWaterError
from .units import finite, operation

SOURCE_KEYS = (
    "approach_max",
    "cw_approach",
    "excess_beyond_approach",
    "cw_slack",
    "tower_fan_hi",
    "confirm_min",
    "require_operational_gate",
    "require_run_proof",
    "startup_delay_min",
    "minimum_active_coverage_pct",
    "min_valid_coverage",
)
CANONICAL = {
    "approachMax": ("approach_max", "identity"),
    "cwApproach": ("cw_approach", "identity"),
    "excessBeyondApproach": ("excess_beyond_approach", "identity"),
    "cwSlack": ("cw_slack", "identity"),
    "confirmationSeconds": ("confirm_min", "divide60"),
    "startupSeconds": ("startup_delay_min", "divide60"),
    "requireOperationalGate": ("require_operational_gate", "identity"),
    "requireRunProof": ("require_run_proof", "identity"),
    "minimumActiveCoverage": ("minimum_active_coverage_pct", "multiply100"),
    "minimumValidCoverage": ("min_valid_coverage", "identity"),
}


def closed(value: Any, names: set[str], code: str, path: str) -> dict[str, Any]:
    if type(value) is not dict or set(value) != names:
        raise CondenserWaterError(code, path, "Expected exact closed object fields.")
    return value


def prepare(value: Any, source_rule: str) -> tuple[float, dict[str, Any]]:
    value = closed(
        value, {"adapter", "pollSeconds", "overrides"}, "parameters", "/parameterization"
    )
    adapter = value["adapter"]
    if adapter not in ("source-parameters-v1", "canonical-si-v1"):
        raise CondenserWaterError(
            "parameters", "/parameterization/adapter", "Unknown parameter adapter."
        )
    poll = finite(value["pollSeconds"], "parameters", "/parameterization/pollSeconds")
    if adapter == "canonical-si-v1" and poll <= 0:
        raise CondenserWaterError(
            "parameters", "/parameterization/pollSeconds", "Canonical cadence must be positive."
        )
    incoming = value["overrides"]
    names = SOURCE_KEYS if adapter == "source-parameters-v1" else tuple(CANONICAL)
    if type(incoming) is not dict or any(key not in names for key in incoming):
        raise CondenserWaterError(
            "parameters", "/parameterization/overrides", "Unknown parameter field."
        )
    converted = {}
    for name in names:
        if name not in incoming:
            continue
        path = "/parameterization/overrides/" + name
        number = finite(incoming[name], "parameters", path)
        target, action = (
            (name, "identity") if adapter == "source-parameters-v1" else CANONICAL[name]
        )
        converted[target] = operation(action, number, path)
    # Handwritten native parameter resolver, never the original Open-FDD package.
    return poll, source.resolve(source_rule, converted)
