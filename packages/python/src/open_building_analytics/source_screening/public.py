"""Normal availability-gated exact and plotting adapters; no screening arithmetic."""

from typing import Any
import json
import pandas as pd
from ..cards import describe
from ..core.result import RuleResult
from ..openfdd_profile._codec import CodecError, microseconds_from_float, seconds_from_microseconds
from .contracts import PROFILE, ScreeningError, definition
from .engine import evaluate_candidate
from .frame import clock


def _same_metadata(actual: object, expected: object) -> bool:
    try:
        return json.dumps(actual, sort_keys=True, allow_nan=False) == json.dumps(
            expected, sort_keys=True, allow_nan=False
        )
    except (TypeError, ValueError):
        return False


def _card(rule_id: str) -> dict[str, Any]:
    card = describe(rule_id)
    capability = card.get("implementations", {}).get("python", {})
    status = capability.get("status") if isinstance(capability, dict) else None
    if not isinstance(status, str) or status not in {"implemented", "verified"}:
        raise NotImplementedError(f"not_implemented: no native Python kernel for {rule_id}")
    rule = definition(rule_id)
    expected = {
        "sourceScreening": {
            "id": PROFILE,
            "sourceRuleId": rule["sourceRuleId"],
            "pollSecondsParameter": "pollSeconds",
        }
    }
    for field, value in (
        ("id", rule["cardId"]),
        ("specVersion", "0.4.0"),
        ("family", "openfdd"),
        ("pipeline", expected),
        ("roles", rule["roles"]),
        ("parameters", rule["parameters"]),
    ):
        if not _same_metadata(card.get(field), value):
            raise ScreeningError(
                "invalid_card", "Card differs from immutable screening metadata", "/card/" + field
            )
    logic = card.get("logic")
    if (
        not isinstance(logic, dict)
        or logic.get("kind") != "procedural"
        or logic.get("steps") != rule["steps"]
    ):
        raise ScreeningError(
            "invalid_card", "Card procedure differs from fixed screening profile", "/card/logic"
        )
    return card


class ScreeningResult(RuleResult):
    """The normal result envelope without an invented Source execution trace."""

    def as_dict(self) -> dict:
        result = super().as_dict()
        result.pop("sourceExecution", None)
        return result


def evaluate_exact(
    rule_id: str,
    frame: pd.DataFrame,
    params: dict | None = None,
    *,
    screening_binding: dict | None = None,
) -> dict:
    """Return all five exact profile fields across the full admitted microsecond domain."""
    _card(rule_id)
    return evaluate_candidate(rule_id, frame, params, screening_binding=screening_binding)


def plotting_clock(frame: pd.DataFrame) -> list[float]:
    """Refuse an unsupported plotting coordinate; never discard successful native points."""
    ticks = [clock(value) for value in frame.index]
    coordinates = [seconds_from_microseconds(tick) for tick in ticks]
    try:
        valid = all(a < b for a, b in zip(coordinates, coordinates[1:])) and all(
            microseconds_from_float(value) == tick
            for value, tick in zip(coordinates, ticks, strict=True)
        )
    except CodecError:
        valid = False
    if not valid:
        raise ScreeningError(
            "unsupported_clock",
            "Exact source clock has no unique absolute binary64 plotting representation; use evaluate_exact",
            "/timeline/timestamps",
        )
    return coordinates


def evaluate_batch(
    rule_id: str,
    frame: pd.DataFrame,
    params: dict | None = None,
    *,
    screening_binding: dict | None = None,
) -> RuleResult:
    """Normal RuleResult adapter. Native config/input/arithmetic failures retain priority."""
    actual = evaluate_exact(rule_id, frame, params, screening_binding=screening_binding)
    coordinates = plotting_clock(frame)
    return ScreeningResult(
        **actual,
        diagnostics={},
        timeline={
            "timestamps": coordinates,
            "raw": actual["raw"],
            "confirmed": actual["confirmed"],
        },
    )
