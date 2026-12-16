"""Private fixture admission and strict original JSON boundary; not a capability gate."""

from dataclasses import dataclass
import json

PROFILE = "openfdd-minimum-oa-postgres-16b34032-v1"
RULE = "openfdd.oa-1"


class Oa1Error(ValueError):
    def __init__(self, code: str, path: str, message: str, sqlstate: str | None = None):
        self.code, self.path, self.sqlstate = code, path, sqlstate
        super().__init__(message)


@dataclass(frozen=True)
class DraftAdmission:
    """Test-only descriptor; never consults or changes registered rule capabilities."""

    profile_id: str = PROFILE
    rule_id: str = RULE
    enabled: bool = False


def preflight(rule_id: object, admission: object) -> None:
    if (
        type(admission) is not DraftAdmission
        or admission.enabled is not True
        or admission.profile_id != PROFILE
        or admission.rule_id != RULE
    ):
        raise Oa1Error("candidate_unavailable", "", "Private OA-1 candidate is unavailable")
    if type(rule_id) is not str or rule_id != RULE:
        raise Oa1Error("rule_identity", "", "Expected exact private OA-1 rule selector")


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate decoded JSON member")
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


def _container_budget(text: str) -> None:
    """Count original lexical containers; quoted/escaped punctuation is data."""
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
                raise ValueError("Draft JSON container depth exceeds96")
        elif char in "}]":
            depth -= 1


def decode(raw: object) -> dict:
    if type(raw) not in (str, bytes):
        raise Oa1Error("request_shape", "", "Request must be strict JSON text or UTF-8 bytes")
    assert isinstance(raw, (str, bytes))
    try:
        text = raw.decode("utf-8", errors="strict") if isinstance(raw, bytes) else raw
        _strings(text)
        _container_budget(text)
        request = json.loads(
            text,
            object_pairs_hook=_pairs,
            parse_constant=_constant,
            parse_int=float,
            parse_float=float,
        )
        _strings(request)
    except (ValueError, UnicodeError, RecursionError) as error:
        raise Oa1Error("strict_json", "", "Request must be strict UTF-8 JSON") from error
    if not isinstance(request, dict):
        raise Oa1Error("request_shape", "", "Request must be a JSON object")
    return request
