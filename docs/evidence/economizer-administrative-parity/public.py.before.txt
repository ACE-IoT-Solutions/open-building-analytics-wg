"""Availability and immutable metadata boundary; native scientific code is separate."""

from functools import lru_cache
import json
from pathlib import Path
from typing import Any

from ..cards import describe
from .kernel import PROFILE, evaluate_candidate
from .validation import CONFIG, CandidateError


@lru_cache(maxsize=1)
def _registry() -> dict:
    return json.loads(Path(__file__).with_name("_registry.json").read_text())


def _same(actual: object, expected: object) -> bool:
    try:
        return json.dumps(actual, sort_keys=True, allow_nan=False) == json.dumps(
            expected, sort_keys=True, allow_nan=False
        )
    except (TypeError, ValueError):
        return False


def _card(rule_id: str) -> None:
    if not isinstance(rule_id, str):
        raise CandidateError("unknown_rule", "Rule ID must be a string", "/ruleId")
    try:
        card = describe(rule_id)
    except KeyError as error:
        raise CandidateError("unknown_rule", "Unknown rule", "/ruleId") from error
    capability = card.get("implementations", {}).get("python", {})
    status = capability.get("status") if isinstance(capability, dict) else None
    if not isinstance(status, str) or status not in {"implemented", "verified"}:
        raise NotImplementedError(f"not_implemented: no native Python kernel for {rule_id}")
    if rule_id not in CONFIG:
        raise CandidateError(
            "invalid_configuration", "Expected an economizer screening profile", "/card/pipeline"
        )
    entry = next(item for item in _registry()["rules"] if item["cardId"] == rule_id)
    pipeline = {
        "economizerScreening": {
            "profileId": PROFILE,
            "sourceId": entry["sourceId"],
            "pollSecondsParameter": "pollSeconds",
        }
    }
    for field, expected in (
        ("id", entry["cardId"]),
        ("family", "openfdd"),
        ("specVersion", "0.4.0"),
        ("pipeline", pipeline),
        ("roles", entry["roles"]),
        ("parameters", entry["parameters"]),
    ):
        if not _same(card.get(field), expected):
            raise CandidateError(
                "invalid_configuration", "Card differs from immutable profile", "/card/" + field
            )
    logic = card.get("logic")
    if (
        not isinstance(logic, dict)
        or logic.get("kind") != "procedural"
        or not _same(logic.get("steps"), entry["steps"])
    ):
        raise CandidateError(
            "invalid_configuration", "Card procedure differs from immutable profile", "/card/logic"
        )


def evaluate_exact(
    rule_id: str,
    frame: object,
    params: object = None,
    *,
    economizer_binding: object = None,
    weather: object = None,
) -> dict[str, Any]:
    """Return the exact five-field batch result; no plotting or trailing hold is invented.

    Availability precedes caller parameters, binding and observations. Weather is a
    passive caller-owned sidecar, qualified separately for ECON-3 and ECON-6.
    """
    _card(rule_id)
    return evaluate_candidate(
        rule_id, frame, params, economizer_binding=economizer_binding, weather=weather
    )
