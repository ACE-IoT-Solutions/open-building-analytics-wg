"""Freeze hand-derived administrative refusals; never import a candidate evaluator."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
BASE = ROOT / "docs/evidence/aircx-input-priority-20261216/missing-root-columns.json"
AUTHORITY = ROOT / "spec/aircx/error-contract.json"


def sha(body):
    return hashlib.sha256(body).hexdigest()


def freeze():
    base = json.loads(BASE.read_bytes())["request"]
    base["frame"] = None
    mutations = [
        (
            "profile-before-unknown-key",
            {"profileId": "wrong", "a/b": True},
            "invalid_configuration",
            "/binding/a~1b",
        ),
        (
            "condition-before-unknown-key",
            {"conditionId": "wrong", "a/b": True},
            "invalid_configuration",
            "/binding/a~1b",
        ),
        (
            "group-before-unknown-key",
            {"groupId": "wrong", "a/b": True},
            "invalid_configuration",
            "/binding/a~1b",
        ),
        (
            "all-three-identities",
            {"profileId": "wrong", "conditionId": "wrong", "groupId": "wrong"},
            "condition_group_mismatch",
            "/binding/conditionId",
        ),
        (
            "profile-with-empty-equipment",
            {"profileId": "wrong", "equipmentId": ""},
            "invalid_configuration",
            "/binding/equipmentId",
        ),
        (
            "unknown-timezone",
            {"reportingTimezone": "OBA/Unregistered_Zone"},
            "unsupported_clock",
            "/binding/reportingTimezone",
        ),
        (
            "empty-timezone",
            {"reportingTimezone": ""},
            "invalid_configuration",
            "/binding/reportingTimezone",
        ),
        (
            "nontext-timezone",
            {"reportingTimezone": 9},
            "invalid_configuration",
            "/binding/reportingTimezone",
        ),
    ]
    proof_cases = [
        (
            "unknown-proof-unit-one",
            "unknown",
            "1",
            None,
            "unsupported_topology",
            "/binding/proof/kind",
        ),
        (
            "unknown-proof-unit-percent",
            "unknown",
            "%",
            None,
            "unsupported_topology",
            "/binding/proof/kind",
        ),
        (
            "unknown-proof-invalid-unit",
            "unknown",
            "invalid",
            None,
            "invalid_configuration",
            "/binding/proof/cohort/unit",
        ),
        ("nontext-proof-unit-one", None, "1", None, "invalid_configuration", "/binding/proof/kind"),
        (
            "nontext-proof-invalid-unit",
            None,
            "invalid",
            None,
            "invalid_configuration",
            "/binding/proof/cohort/unit",
        ),
        (
            "unknown-proof-empty-cohort-id",
            "unknown",
            "1",
            "",
            "invalid_configuration",
            "/binding/proof/cohort/cohortId",
        ),
    ]
    for name, kind, unit, cohort_id, code, path in proof_cases:
        proof = deepcopy(base["aircx_binding"]["proof"])
        proof["kind"] = kind
        proof["cohort"]["unit"] = unit
        if cohort_id is not None:
            proof["cohort"]["cohortId"] = cohort_id
        mutations.append((name, {"proof": proof}, code, path))
    records = []
    for name, mutation, code, path in mutations:
        request = deepcopy(base)
        request["aircx_binding"].update(mutation)
        value = {
            "id": name,
            "request": request,
            "expected": {"error": {"code": code, "path": path}},
        }
        body = (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()
        target = HERE / f"{name}.json"
        if target.exists():
            raise ValueError("Preserve the original freeze")
        target.write_bytes(body)
        records.append({"id": name, "path": target.name, "sha256": sha(body)})
    index = {
        "basis": "Hand-derived static pointer ordering and selector/type semantics, not detector output",
        "authority": str(AUTHORITY.relative_to(ROOT)),
        "authoritySha256": sha(AUTHORITY.read_bytes()),
        "base": str(BASE.relative_to(ROOT)),
        "baseSha256": sha(BASE.read_bytes()),
        "cases": records,
    }
    (HERE / "controls.json").write_text(json.dumps(index, indent=2) + "\n")


if __name__ == "__main__":
    freeze()
