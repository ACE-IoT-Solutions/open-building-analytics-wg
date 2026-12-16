"""Versioned source-scoped FCU evidence; never a full legacy response comparison."""

import hashlib
from collections.abc import Iterator
from typing import Any

from conformance.unitary_fcu import IDS, compare, loads

INVENTORY = "conformance/_generated/unitary_fcu_scoped_authority.json"
SHA256 = "d93cd84d5a21b72d97c71ebbd767ad3cbed9c40e9c3100cbaada39623a459e01"
DIRECTORY = "conformance/_generated/unitary-fcu-scoped-v1"
SUMMARY_FIELDS = ("status", "activeSeconds", "coveredSeconds", "faultSeconds")
RESULT_FIELDS = ("policyId", "raw", "unsuppressedConfirmed", "confirmed")


def authority_paths(root):
    body = (root / INVENTORY).read_bytes()
    if hashlib.sha256(body).hexdigest() != SHA256:
        raise ValueError("Scoped FCU inventory checksum mismatch")
    paths = [root / INVENTORY, root / "conformance/unitary_fcu_scoped.py"]
    for name, digest in loads(body).items():
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Scoped FCU authority checksum mismatch: {name}")
        paths.append(path)
    return paths


def _unique(rows):
    result = {}
    for row in rows:
        key = row["caseId"]
        if key in result:
            raise ValueError("Duplicate scoped FCU identity")
        result[key] = row
    return result


def scientific_projection(result):
    """Only the approved truth, status and durations; exclude diagnostic variants."""
    return {
        **{key: result[key] for key in RESULT_FIELDS},
        "summary": {key: result["summary"][key] for key in SUMMARY_FIELDS},
    }


def cases(root, rule_id) -> Iterator[dict[str, Any]]:
    if rule_id not in IDS:
        raise ValueError("Unknown canonical FCU rule ID")
    authority_paths(root)
    directory = root / DIRECTORY
    requests = _unique(loads((directory / "requests.json").read_bytes()))
    expectations = _unique(loads((directory / "expectations.json").read_bytes()))
    ledger = _unique(loads((directory / "qualification-ledger.json").read_bytes()))
    if requests.keys() != expectations.keys() or len(requests) != 228 or len(ledger) != 44:
        raise ValueError("Scoped FCU membership differs")
    scientific = 0
    qualified = 0
    for identity, expected in expectations.items():
        item = requests[identity]
        if expected.get("detectorComparable") is True:
            scientific += 1
            original_id = identity.removesuffix("#qualified-fixture")
            original = root / expected["authority"]
            literal = loads(original.read_bytes())
            if compare(expected["literalExpected"], literal):
                raise ValueError("Scoped FCU original expected response differs")
            if identity != original_id:
                qualified += 1
                evidence = ledger[original_id]
                for name, key in [
                    ("case.json", "sourceCaseSha256"),
                    ("expected.json", "sourceExpectedSha256"),
                ]:
                    if (
                        hashlib.sha256((root / original_id / name).read_bytes()).hexdigest()
                        != evidence[key]
                    ):
                        raise ValueError("Qualified FCU source hash differs")
                base = requests[original_id]["requestJson"]
                if hashlib.sha256(base.encode()).hexdigest() != evidence["originalRequestSha256"]:
                    raise ValueError("Qualified FCU original request differs")
                before = loads(base)
                after = loads(item["requestJson"])
                if "returnSensorInstalled" in before["unitaryBinding"]:
                    raise ValueError("Qualified FCU original flag already present")
                before["unitaryBinding"]["returnSensorInstalled"] = True
                if compare(after, before) or not all(evidence["checks"].values()):
                    raise ValueError("Qualified FCU projection is not one approved flag assertion")
                if evidence["qualifiedForProspectiveFixtureProjection"] is not True:
                    raise ValueError("FCU fixture lacks source qualification")
            if item["selectedId"] == rule_id:
                yield {
                    "id": "scientific:" + original_id,
                    "ruleId": rule_id,
                    "request": item["requestJson"],
                    "scope": "scientific",
                    "inputIdentity": identity,
                    "expected": scientific_projection(literal),
                }
        elif not expected.get("preflightGap") and item["selectedId"] == rule_id:
            literal = expected["literalExpected"]
            if "pointerProjection" in expected:
                literal = {
                    "kind": "refusal",
                    "code": literal["error"]["code"],
                    "path": "/timestampsUtc/1",
                }
            yield {
                "id": "transport:" + identity,
                "ruleId": rule_id,
                "request": item["requestJson"],
                "scope": "transport",
                "expected": literal,
            }
    if scientific != 107 or qualified != 44:
        raise ValueError("Scoped FCU scientific cohort differs")


def differences(actual, case):
    """Compare only explicitly declared scientific or transport evidence."""
    if case["scope"] == "scientific":
        try:
            return compare(scientific_projection(actual["result"]), case["expected"])
        except (KeyError, TypeError):
            return ["Missing native scientific result"]
    expected = case["expected"]
    if expected["kind"] == "admitted":
        return (
            []
            if "error" not in actual and all(k in actual for k in ("result", "trace"))
            else ["Native admission differs"]
        )
    error = actual.get("error", {})
    return compare(
        {"code": error.get("code"), "path": error.get("path")},
        {key: expected[key] for key in ("code", "path")},
    )
