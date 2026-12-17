"""Local strict JSON boundary and unavailable-by-default private descriptor."""

from dataclasses import dataclass
import json

from .errors import Chw1Error

PROFILE = "openfdd-chw-low-dt-postgres-16b34032-v1"
RULE = "openfdd.chw-1"


@dataclass(frozen=True)
class DraftAdmission:
    profile_id: str = PROFILE
    rule_id: str = RULE
    enabled: bool = False


def preflight(selector: object, admission: object) -> None:
    if (
        type(admission) is not DraftAdmission
        or admission.enabled is not True
        or admission.profile_id != PROFILE
        or admission.rule_id != RULE
    ):
        raise Chw1Error("candidate_unavailable", "", "Private CHW-1 candidate is unavailable")
    if type(selector) is not str or selector != RULE:
        raise Chw1Error("rule_identity", "", "Expected exact private CHW-1 selector")


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate decoded member")
        result[key] = value
    return result


def _constant(_):
    raise ValueError("Nonstandard JSON number")


def _strings(value):
    if isinstance(value, str):
        if any(0xD800 <= ord(char) <= 0xDFFF for char in value):
            raise ValueError("Unpaired Unicode surrogate")
    elif isinstance(value, dict):
        for key, item in value.items():
            _strings(key)
            _strings(item)
    elif isinstance(value, list):
        for item in value:
            _strings(item)


def _budget(text):
    depth = 0
    quoted = escaped = False
    for char in text:
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in "{[":
            depth += 1
            if depth > 96:
                raise ValueError("Private JSON container depth exceeds96")
        elif char in "}]":
            depth -= 1


def decode(raw: object) -> dict:
    if type(raw) not in (str, bytes):
        raise Chw1Error("request_shape", "", "Expected strict JSON text or UTF8 bytes")
    assert isinstance(raw, (str, bytes))
    try:
        text = raw.decode("utf8", errors="strict") if isinstance(raw, bytes) else raw
        _strings(text)
        _budget(text)
        root = json.loads(
            text,
            object_pairs_hook=_pairs,
            parse_constant=_constant,
            parse_int=float,
            parse_float=float,
        )
        _strings(root)
    except (ValueError, UnicodeError, RecursionError) as error:
        raise Chw1Error("strict_json", "", "Expected strict UTF8 JSON") from error
    if not isinstance(root, dict):
        raise Chw1Error("request_shape", "", "Expected source-history object")
    return root
