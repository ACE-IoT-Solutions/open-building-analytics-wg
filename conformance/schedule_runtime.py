"""Pinned original PostgreSQL authority transport; no fault evaluation or candidate answers."""

from datetime import datetime
from decimal import Decimal
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import struct
import tarfile
from typing import Any

PROFILE = "openfdd-schedule-runtime-pg17.12-source-v1"
SLUGS = ("sched-1", "sched-247", "sched-motor-offhrs", "short-cycle")
INVENTORY = "conformance/schedule_runtime_authority.json"
INVENTORY_SHA256 = "8b7ac80b6180bd2283f142be5d03fb661dbf3ad1fa49b326064b0e23b2f628be"
PG = "docs/evidence/openfdd-schedule-runtime-source-contract-20261215/pg17-qualification"


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate authority key: {key}")
        result[key] = value
    return result


def _constant(token):
    raise ValueError(f"Non-JSON constant: {token}")


def loads(body):
    return json.loads(body, object_pairs_hook=_object, parse_constant=_constant)


def authority_paths(root):
    """Fail early on absent context; inventory bytes themselves have a fixed anchor."""
    body = (root / INVENTORY).read_bytes()
    if hashlib.sha256(body).hexdigest() != INVENTORY_SHA256:
        raise ValueError("Schedule authority inventory checksum mismatch")
    pins = loads(body)
    paths = [root / INVENTORY, root / "conformance/schedule_runtime.py"]
    for name, expected in pins.items():
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Schedule source authority checksum mismatch: {name}")
        paths.append(path)
    return paths


@lru_cache(maxsize=4)
def _archives(root):
    authority_paths(root)
    paths = [root / PG / "first-pg-observations.tar.gz"]
    paths.extend((root / PG / "original28-traces/_generated").glob("*.tar.gz"))
    result = {}
    for path in paths:
        with tarfile.open(path) as archive:
            for member in archive.getmembers():
                if member.isfile() and member.name.endswith(
                    ("first-original.json", "first-trace.json", "first-trace-lexemes.json")
                ):
                    if member.name in result:
                        raise ValueError("Duplicate source observation member")
                    stream = archive.extractfile(member)
                    if stream is None:
                        raise ValueError("Missing original archive member")
                    result[member.name] = loads(stream.read())
    return result


def number(value, oid):
    """FLOAT8 text denotes the stored binary64; NUMERIC text denotes exact decimal."""
    if value is None:
        return None
    if oid == 701:
        projected = float(value)
    elif oid in (20, 21, 23, 1700):
        projected = float(Decimal(str(value)))
    else:
        raise ValueError(f"Unexpected original numeric type OID: {oid}")
    if not math.isfinite(projected):
        raise ValueError("Nonfinite source projection")
    return projected


def decode_case(path, rule_id, *, root) -> dict[str, Any]:
    """Return exact raw request plus original typed observations or hand refusal."""
    slug = rule_id.removeprefix("openfdd.")
    if slug not in SLUGS or rule_id != "openfdd." + slug:
        raise ValueError("Unknown canonical schedule rule ID")
    ledger_path = root / f"spec/profiles/{PROFILE}/_generated/{slug}-corpus.json"
    # Recheck the small ledger on every call; archives are checked once per isolated root.
    pins = loads((root / INVENTORY).read_bytes())
    if (
        hashlib.sha256(ledger_path.read_bytes()).hexdigest()
        != pins[ledger_path.relative_to(root).as_posix()]
    ):
        raise ValueError("Schedule corpus checksum mismatch")
    ledger = loads(ledger_path.read_bytes())
    if ledger["ruleId"] != slug.upper():
        raise ValueError("Schedule corpus rule identity mismatch")
    matches = [m for m in ledger["members"] if m["id"] == path.parent.name]
    if (
        len(matches) != 1
        or path != root / f"rules/openfdd/{slug}/vectors/{path.parent.name}/request.json"
    ):
        raise ValueError("Schedule case has no unique corpus membership")
    member = matches[0]
    for name, expected in member["files"].items():
        if hashlib.sha256((path.parent / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Schedule literal checksum mismatch: {name}")
    authority = loads(path.with_name("authority.json").read_bytes())
    identity = slug + "/" + member["id"]
    if authority["caseId"] != identity:
        raise ValueError("Schedule source identity mismatch")
    for local, key in [("request.json", "sourceRequest"), ("expected.json", "sourceExpected")]:
        original = root / authority[key]
        body = original.read_bytes()
        if (
            hashlib.sha256(body).hexdigest() != pins[authority[key]]
            or body != (path.parent / local).read_bytes()
        ):
            raise ValueError("Schedule original hand authority mismatch")
    observations = _archives(root)
    literal = path.read_text()
    try:
        request = loads(literal)
    except ValueError:
        request = {}
    answer = loads(path.with_name("expected.json").read_bytes())
    if answer["caseId"] != identity:
        raise ValueError("Schedule hand answer identity mismatch")
    expected = {"profile": PROFILE, "ruleId": request.get("ruleId")}
    hand = answer["expectation"]
    if hand["kind"] == "adapter_error":
        expected["error"] = hand["error"]
    else:
        if request["profile"] != PROFILE or request["ruleId"] != slug.upper():
            raise ValueError("Schedule request identity mismatch")
        prefix = "observations-v2/cases/" + identity + "/"
        original = observations[prefix + "first-original.json"]
        if len(original["rows"]) != 1 or original["columns"][0] != "equipment_id":
            raise ValueError("Schedule original summary shape differs")
        row = original["rows"][0]
        if row[0] != request["equipment"]["id"]:
            raise ValueError("Schedule original equipment identity differs")
        expected["equipmentId"] = row[0]
        expected["summary"] = {
            key: value if oid == 25 else number(value, oid)
            for key, oid, value in zip(
                original["columns"][1:], original["typeOids"][1:], row[1:], strict=True
            )
        }
        trace = observations.get(prefix + "first-trace.json")
        if trace is None:
            trace = observations["observations/cases/" + identity + "/first-trace-lexemes.json"]
            columns = [c["name"] for c in trace["columns"]]
            oids = [c["typeOid"] for c in trace["columns"]]
        else:
            columns, oids = trace["columns"], trace["typeOids"]
        if columns != ["timestamp_utc", "raw", "confirmed", "physical_held", "counted"]:
            raise ValueError("Unexpected original trace columns")
        rows = trace["rows"]
        if oids[:3] != [1184, 23, 23] or oids[3:] not in ([1700, 1700], [701, 701]):
            raise ValueError("Original trace type identity differs")
        if any(len(row) != 5 for row in rows):
            raise ValueError("Original trace row shape differs")
        if len(rows) != len(request["timestampsUtc"]):
            raise ValueError("Original trace row count differs")
        for row, stamp in zip(rows, request["timestampsUtc"], strict=True):
            if datetime.fromisoformat(row[0]) != datetime.fromisoformat(stamp):
                raise ValueError("Original trace timestamp identity differs")
        if any(str(r[i]) not in ("0", "1") for r in rows for i in (1, 2)):
            raise ValueError("Original trace flag kind differs")
        expected["trace"] = {
            "timestampUtc": request["timestampsUtc"],
            "raw": [bool(int(r[1])) for r in rows],
            "confirmed": [bool(int(r[2])) for r in rows],
            "heldSeconds": [number(r[3], oids[3]) for r in rows],
            "countedSeconds": [number(r[4], oids[4]) for r in rows],
        }
    return {"id": member["id"], "request": literal, "expected": expected}


def compare(actual, expected, path=""):
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or actual.keys() != expected.keys():
            return [f"{path}: exact keys differ"]
        return [
            error for k, v in expected.items() for error in compare(actual[k], v, path + "/" + k)
        ]
    if isinstance(expected, list):
        if not isinstance(actual, list) or len(actual) != len(expected):
            return [f"{path}: array kind/length differs"]
        return [
            error for i, v in enumerate(expected) for error in compare(actual[i], v, f"{path}/{i}")
        ]
    if type(expected) in (int, float):
        if type(actual) not in (int, float) or struct.pack(">d", float(actual)) != struct.pack(
            ">d", float(expected)
        ):
            return [f"{path}: exact binary64 differs"]
    elif type(actual) is not type(expected) or actual != expected:
        return [f"{path}: exact scalar differs"]
    return []


def copy_context(source, destination):
    """Copy every shared authority dependency into an isolated source context."""
    import shutil

    if (source / "conformance/apar_axon_authority.py").exists():
        from conformance.apar_axon_authority import copy_context as copy_apar_context

        copy_apar_context(source, destination)

    if (source / "conformance/unitary_fcu.py").exists():
        from conformance.unitary_fcu import copy_context as copy_fcu_context

        copy_fcu_context(source, destination)
    for path in authority_paths(source):
        target = destination / path.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)


if __name__ == "__main__":
    import sys

    root = Path(sys.argv[1]).resolve()
    rule_id = sys.argv[2]
    authority_paths(root)
    for path in sorted(
        (root / "rules/openfdd" / rule_id.removeprefix("openfdd.")).glob("vectors/*/request.json")
    ):
        print(json.dumps(decode_case(path, rule_id, root=root), allow_nan=False))
