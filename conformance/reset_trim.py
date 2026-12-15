"""Literal RESET/TRIM custody and complete rich-JSON comparison; no rule arithmetic."""

import hashlib
import json
import math
from pathlib import Path
import struct

PROFILE = "openfdd-reset-trim-pg17.12-fixed-v1"
RULES = {"openfdd.reset-1": "RESET-1", "openfdd.trim-1": "TRIM-1"}
FLAGS = {"raw_fault", "proof_active", "gap_after", "confirmed"}
KINDS = {"fault", "healthy", "boundary", "missing", "irregular", "gap", "gate-off"}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate literal JSON key: {key}")
        result[key] = value
    return result


def _constant(token):
    raise ValueError(f"Non-JSON literal constant: {token}")


def _read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=_object, parse_constant=_constant)


def _records(root, rule_id):
    if rule_id not in RULES:
        raise ValueError("Rule is outside the RESET/TRIM literal corpus")
    slug = rule_id.removeprefix("openfdd.")
    entries = _read(root / "spec/profiles" / PROFILE / f"{slug}-corpus.json").get("cases")
    if not isinstance(entries, list) or not entries:
        raise ValueError("Missing literal corpus membership")
    ids, paths = set(), set()
    for record in entries:
        if (
            not isinstance(record, dict)
            or not {"id", "ruleId", "kind", "path", "sha256"} <= record.keys()
        ):
            raise ValueError("Malformed literal corpus record")
        identity = record["id"]
        expected_path = f"rules/openfdd/{slug}/vectors/{identity}/case.json"
        if (
            not isinstance(identity, str)
            or not identity
            or "/" in identity
            or "\\" in identity
            or record["ruleId"] != rule_id
            or not isinstance(record["kind"], str)
            or record["kind"] not in KINDS
            or record["path"] != expected_path
            or identity in ids
            or expected_path in paths
        ):
            raise ValueError("Invalid or duplicate literal corpus identity")
        ids.add(identity)
        paths.add(expected_path)
    actual = {
        p.relative_to(root).as_posix()
        for p in (root / "rules/openfdd" / slug).glob("vectors/*/case.json")
    }
    if paths != actual:
        raise ValueError("Literal corpus membership differs from fixture paths")
    return entries


def decode_case(path: Path, rule_id=None, *, root=None):
    """Verify custody and return the original composite without projection/coercion."""
    path = path.resolve()
    root = path.parents[5] if root is None else Path(root).resolve()
    if rule_id is None:
        rule_id = "openfdd." + path.parents[2].name
    relative = path.relative_to(root).as_posix()
    matches = [record for record in _records(root, rule_id) if record["path"] == relative]
    if len(matches) != 1:
        raise ValueError("Literal case has no unique corpus authority")
    record = matches[0]
    if hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
        raise ValueError("Literal case checksum mismatch")
    case = _read(path)
    if (
        not isinstance(case, dict)
        or set(case) != {"case_id", "kind", "request", "expected", "authority"}
        or case["case_id"] != record["id"]
        or case["kind"] != record["kind"]
        or not isinstance(case["authority"], dict)
        or not isinstance(case["request"], dict)
        or case["request"].get("profile_id") != PROFILE
        or case["request"].get("rule_id") != RULES[rule_id]
        or not isinstance(case["expected"], dict)
    ):
        raise ValueError("Literal case identity/shape differs from corpus authority")
    return case


def request_json(path: Path, rule_id=None, *, root=None):
    """Extract verified request text, preserving key order and number lexemes."""
    decode_case(path, rule_id, root=root)
    text = path.read_text()
    decoder = json.JSONDecoder()
    index = text.index("{") + 1
    while True:
        index += len(text[index:]) - len(text[index:].lstrip())
        key, index = decoder.raw_decode(text, index)
        index += len(text[index:]) - len(text[index:].lstrip())
        if text[index] != ":":
            raise ValueError("Literal object separator missing")
        index += 1
        index += len(text[index:]) - len(text[index:].lstrip())
        start = index
        _, index = decoder.raw_decode(text, index)
        if key == "request":
            return text[start:index]
        index += len(text[index:]) - len(text[index:].lstrip())
        if text[index] != ",":
            raise ValueError("Literal request member missing")
        index += 1


def _number_equal(actual, expected):
    try:
        return (
            math.isfinite(actual)
            and math.isfinite(expected)
            and struct.pack(">d", float(actual)) == struct.pack(">d", float(expected))
        )
    except (OverflowError, ValueError):
        return False


def _summaries(value):
    if not isinstance(value, list):
        raise ValueError("source_summary must be an array")
    result = {}
    for row in value:
        if not isinstance(row, dict) or not isinstance(row.get("equipment_id"), str):
            raise ValueError("source_summary needs equipment identities")
        key = row["equipment_id"]
        if not key or key in result:
            raise ValueError("source_summary needs unique nonempty equipment identities")
        result[key] = row
    return result


def compare(actual, expected, path=""):
    """Require exact kinds/keys/text/NULL and finite binary64 bits; no tolerance."""
    if isinstance(actual, bool) or isinstance(expected, bool):
        equal = type(actual) is type(expected) and actual == expected
    elif (
        len(path.split("/")) == 4
        and path.startswith("/timeline/")
        and path.rsplit("/", 1)[-1] in FLAGS
    ):
        equal = type(actual) is int and type(expected) is int and actual == expected
    elif isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        equal = _number_equal(actual, expected)
    elif type(actual) is not type(expected):
        equal = False
    elif isinstance(expected, dict):
        if actual.keys() != expected.keys():
            return [f"{path}: object keys differ"]
        errors = []
        for key in expected:
            a, e = actual[key], expected[key]
            if path == "" and key == "source_summary":
                try:
                    a, e = _summaries(a), _summaries(e)
                except ValueError as error:
                    errors.append(f"{path}/{key}: {error}")
                    continue
            errors.extend(compare(a, e, f"{path}/{key}"))
        return errors
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            return [f"{path}: array lengths differ"]
        return [
            error
            for index, (a, e) in enumerate(zip(actual, expected, strict=True))
            for error in compare(a, e, f"{path}/{index}")
        ]
    else:
        equal = actual == expected
    return [] if equal else [f"{path}: expected {expected!r}, got {actual!r}"]
