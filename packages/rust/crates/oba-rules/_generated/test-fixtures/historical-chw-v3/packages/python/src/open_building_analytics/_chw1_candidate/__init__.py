"""Private CHW-1 source candidate; no public package dispatch or capability."""

from dataclasses import dataclass

from .admission import PROFILE, decode, preflight
from .engine import group
from .errors import Chw1Error
from .input import ROLES, prepare
from .parameters import prepare as parameters


@dataclass(frozen=True)
class Output:
    envelope: dict
    raw_request: bytes


def run(selector, raw, admission=None, *, missing_relation_column=None):
    preflight(selector, admission)
    root = decode(raw)
    groups = prepare(root)
    selected = parameters(root)
    if missing_relation_column is not None:
        if missing_relation_column not in ROLES:
            raise Chw1Error("columns", "", "Unknown relation-column control")
        raise Chw1Error(
            "source_execution_error", "", "Source relation column does not exist", "42703"
        )
    # Build locally; a later group failure never yields a successful prefix.
    aggregates = [group(identity, rows, selected) for identity, rows in groups]
    return Output(
        {"profileId": PROFILE, "aggregates": aggregates},
        raw.encode("utf8") if isinstance(raw, str) else raw,
    )
