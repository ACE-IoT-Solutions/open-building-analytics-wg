"""Named actual-DataFrame canonical API; full typed19 remains separate from default run()."""

from typing import TYPE_CHECKING, Any, TypedDict, NotRequired, Unpack
from .errors import PROFILE, RULES, ZoneComfortError
from .gate import ensure_available

if TYPE_CHECKING:
    import pandas as pd


class Complete19(TypedDict):
    rule_id: str
    equipment_id: str
    status: str
    applicable: bool
    site_id: str
    building_id: str
    equipment_type: str
    missing_roles: list[str]
    fault_hours: float | None
    fault_pct: float | None
    sample_count: int
    fault_sample_count: int
    metrics: dict[str, Any]
    debug: Any
    notes: str | None
    raw_fault: "pd.Series | None"
    confirmed_fault: "pd.Series | None"
    plot_series: "dict[str,pd.Series]"
    params_fingerprint: str


def preflight(rule_id: object) -> None:
    ensure_available()
    if type(rule_id) is not str or rule_id not in RULES:
        raise ZoneComfortError(
            "rule_identity", "/ruleId", "Expected an exact canonical zone3 selector."
        )


class ZoneConfiguration(TypedDict):
    binding: object
    equipment_id: str
    equipment_kind: str
    poll_seconds: object
    params_by_rule: NotRequired[object]
    weather_frame: NotRequired["pd.DataFrame | None"]
    weather_binding: NotRequired[object]
    site_id: NotRequired[str]
    building_id: NotRequired[str]
    equipment_type: NotRequired[str]
    require_operational_gates: NotRequired[bool]
    skip_weather_merge: NotRequired[bool]
    apply_quality: NotRequired[bool]


def evaluate_zone_comfort(
    rule_id: object, frame: "pd.DataFrame", **configuration: Unpack[ZoneConfiguration]
) -> Complete19 | dict:
    """Gate before keyword-shape/native binding, then forward the complete configuration untouched."""
    preflight(rule_id)
    from ._native.canonical_zone3.api import evaluate_frame

    return evaluate_frame(rule_id, frame, **configuration)


__all__ = [
    "PROFILE",
    "RULES",
    "ZoneComfortError",
    "Complete19",
    "ZoneConfiguration",
    "preflight",
    "evaluate_zone_comfort",
]
