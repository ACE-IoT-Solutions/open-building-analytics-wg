"""Pinned independent full FCU hand envelopes; no evaluator or legacy projection.

The 107 legacy scientific comparisons, 76 transport controls and 13 strict legacy
conflicts remain separate evidence. This loader never converts those conflicts to
full-response passes. Its authority is exactly the 47 independently reviewed hand
responses, under the versioned native diagnostic profile.
"""

import hashlib
from pathlib import Path
import shutil
import struct

import json


def loads(body):
    def object_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate authority key: {key}")
            result[key] = value
        return result

    def constant(token):
        raise ValueError(f"Non-JSON constant: {token}")

    return json.loads(body, object_pairs_hook=object_pairs, parse_constant=constant)


INVENTORY = "conformance/_generated/unitary_fcu_authority.json"
INVENTORY_SHA256 = "2f0c339cdeffc85b758475bd1b5a07261be2b2fc437fdda0cb97b1b6aa5a5384"
IDS = tuple(f"g36.fcu.fc{i:02d}" for i in range(1, 6))


def _inventory(root):
    body = (root / INVENTORY).read_bytes()
    if hashlib.sha256(body).hexdigest() != INVENTORY_SHA256:
        raise ValueError("FCU authority inventory checksum mismatch")
    inventory = loads(body)
    ids = [r["id"] for r in inventory["records"]]
    if len(ids) != 47 or len(set(ids)) != len(ids):
        raise ValueError("FCU authority duplicate or missing identities")
    for record in inventory["records"]:
        if record["ruleId"] not in IDS:
            raise ValueError("FCU authority unknown rule")
    return inventory


def authority_paths(root):
    """Check every frozen authority dependency, without cached validation."""
    inventory = _inventory(root)
    paths = [root / INVENTORY, root / "conformance/unitary_fcu.py"]
    for name, digest in inventory["pins"].items():
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"FCU authority checksum mismatch: {name}")
        paths.append(path)
    if (root / "conformance/unitary_fcu_scoped.py").exists():
        from conformance.unitary_fcu_scoped import authority_paths as scoped_paths

        paths.extend(scoped_paths(root))
    return paths


def cases(root, rule_id=None):
    """Yield literal request text and untouched complete independent responses."""
    if rule_id is not None and rule_id not in IDS:
        raise ValueError("Unknown canonical FCU rule ID")
    authority_paths(root)
    for record in _inventory(root)["records"]:
        if rule_id is not None and record["ruleId"] != rule_id:
            continue
        answer = loads((root / record["expected"]).read_bytes())
        if answer["ruleId"] != record["ruleId"]:
            raise ValueError("FCU authority response identity differs")
        yield {
            "id": record["id"],
            "ruleId": record["ruleId"],
            "request": (root / record["request"]).read_text(),
            "expected": answer,
        }


def compare(actual, expected, path=""):
    """Exact JSON kinds and binary64 values, including negative zero."""
    if type(expected) is dict:
        if type(actual) is not dict or actual.keys() != expected.keys():
            return [f"{path}: exact keys differ"]
        return [e for k in expected for e in compare(actual[k], expected[k], path + "/" + k)]
    if type(expected) is list:
        if type(actual) is not list or len(actual) != len(expected):
            return [f"{path}: array kind/length differs"]
        return [e for i, v in enumerate(expected) for e in compare(actual[i], v, f"{path}/{i}")]
    if type(expected) in (int, float):
        if type(actual) not in (int, float) or struct.pack(">d", actual) != struct.pack(
            ">d", expected
        ):
            return [f"{path}: exact binary64 differs"]
    elif type(actual) is not type(expected) or actual != expected:
        return [f"{path}: exact scalar differs"]
    return []


def copy_context(source, destination):
    """Copy verified source authority into extracted package and test contexts."""
    for path in authority_paths(Path(source)):
        target = Path(destination) / path.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)


def native_cases(root, rule_id):
    """Validate additive native literals against their immutable source membership."""
    originals = {case["id"]: case for case in cases(root, rule_id)}
    folder = root / "rules/g36.fcu" / rule_id.rsplit(".", 1)[1] / "native-vectors"
    paths = sorted(folder.glob("*/authority.json"))
    seen = set()
    inventory = _inventory(root)
    source_records = {record["id"]: record for record in inventory["records"]}
    for path in paths:
        authority = loads(path.read_bytes())
        identity = authority["authorityId"]
        if identity not in originals or identity in seen:
            raise ValueError("Unknown or duplicate FCU native authority membership")
        seen.add(identity)
        record = source_records[identity]
        expected_metadata = {
            "caseId": "native:" + identity,
            "authorityId": identity,
            "ruleId": rule_id,
            "diagnosticProfile": "oba-unitary-fcu-json-diagnostics-v1",
            "sourceRequest": record["request"],
            "sourceExpected": record["expected"],
            "requestSha256": inventory["pins"][record["request"]],
            "expectedSha256": inventory["pins"][record["expected"]],
        }
        if authority != expected_metadata or path.parent.name != identity.replace("/", "--"):
            raise ValueError("FCU native authority identity differs")
        for kind in ("request", "expected"):
            if (path.parent / (kind + ".json")).read_bytes() != (root / record[kind]).read_bytes():
                raise ValueError("FCU native literal differs from frozen source")
        yield {**originals[identity], "id": "native:" + identity}
    if seen != originals.keys():
        raise ValueError("Missing FCU native authority membership")


if __name__ == "__main__":
    import sys

    root = Path(sys.argv[1]).resolve()
    sys.path.insert(0, str(root))
    from conformance.unitary_fcu_scoped import cases as scoped_cases

    for case in [*native_cases(root, sys.argv[2]), *scoped_cases(root, sys.argv[2])]:
        print(json.dumps(case, allow_nan=False))
