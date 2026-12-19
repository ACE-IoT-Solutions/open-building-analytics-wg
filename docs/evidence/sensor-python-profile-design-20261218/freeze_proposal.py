"""Source/data-only four-card/profile proposal. Never applies canonical files."""

from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path("/tmp/oba-native-profiles-sql-portal-integration-20261216")
OUT = Path("/tmp/oba-sensor-python-profile-proposal-level2-20261218")
HERE = Path(__file__).resolve().parent
SOURCE = Path("/tmp/oba-openfdd-sensor-reference-first-20261217/source-closure-corrected1")
REFERENCE = Path("/tmp/oba-sensor-pandas-unified-native-expected-proposal-20261217/MANIFEST.json")
COMMIT = "16b34032255f76fc4ff527c094c1b63f6f7085bd"
POLICY = "openfdd-sensor-sweeps-16b34032-pandas-product-v1"
OUTPUT = "oba-openfdd-sv-indexed-product-v1"
AUTHORITY = "oba-openfdd-sv-pandas-hand-source-20261217-v1"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=True, allow_nan=False, indent=2) + "\n").encode()


def save(name, raw):
    path = OUT / "postimages" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return {"path": name, "sha256": sha(raw)}


def main():
    OUT.mkdir(exist_ok=False)
    design = json.loads((HERE / "_generated/profile-design.json").read_bytes())
    assert (
        sha(REFERENCE.read_bytes())
        == "77cbc5962d24009723bdc48e7418ca8dde7bf6fab188a69b361fd1be39fdce54"
    )
    cases = json.loads(REFERENCE.read_bytes())["cases"]
    sources = json.loads((SOURCE.parent / "source-closure-corrected1-MANIFEST.json").read_bytes())[
        "members"
    ]
    authority = []
    for name, ref in sorted(sources.items()):
        raw = (
            os.readlink(SOURCE / name).encode("utf-8")
            if ref["mode"] == "120000"
            else (SOURCE / name).read_bytes()
        )
        assert sha(raw) == ref["sha256"] and len(raw) == ref["bytes"]
        stored = name + ".symlink-definition.txt" if ref["mode"] == "120000" else name
        witness = save("spec/sensor-sweeps/v1/authority/original-16b/" + stored, raw)
        witness.update(originalPath=name, originalMode=ref["mode"])
        authority.append(witness)
    original28 = Path(design["original28Witness"]["path"])
    assert sha(original28.read_bytes()) == design["original28Witness"]["sha256"]
    authority.append(
        save("spec/sensor-sweeps/v1/authority/original-hand28.json", original28.read_bytes())
    )
    authority_ref = save(
        "spec/sensor-sweeps/v1/authority-index.json",
        encoded(
            {
                "authorityId": AUTHORITY,
                "sourceCommit": COMMIT,
                "scope": "136 pinned source byte witnesses and unchanged original28 partial hand records; complete124 membership is separate",
                "files": authority,
            }
        ),
    )
    response = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "oneOf": [],
    }
    item = {
        "type": "object",
        "required": ["result", "index", "raw", "confirmed", "plotSeries", "debug", "seriesIndices"],
        "additionalProperties": False,
        "properties": {
            "result": {
                "type": "object",
                "required": [
                    "rule_id",
                    "equipment_id",
                    "site_id",
                    "building_id",
                    "equipment_type",
                    "status",
                    "applicable",
                    "missing_roles",
                    "fault_hours",
                    "fault_pct",
                    "sample_count",
                    "fault_sample_count",
                    "metrics",
                    "evidence",
                    "notes",
                    "params_fingerprint",
                ],
                "additionalProperties": False,
                "properties": {},
            },
            "index": {"type": "object"},
            "raw": {"type": ["array", "null"], "items": {"type": ["boolean", "null"]}},
            "confirmed": {"type": ["array", "null"], "items": {"type": ["boolean", "null"]}},
            "plotSeries": {"type": "object", "additionalProperties": {"type": "array"}},
            "debug": {"type": ["object", "null"]},
            "seriesIndices": {
                "type": "object",
                "required": ["raw", "confirmed", "plots", "debug"],
                "additionalProperties": False,
                "properties": {
                    key: {"type": ["object", "null"]}
                    for key in ["raw", "confirmed", "plots", "debug"]
                },
            },
        },
    }
    strings = [
        "rule_id",
        "equipment_id",
        "site_id",
        "building_id",
        "equipment_type",
        "status",
        "notes",
        "params_fingerprint",
    ]
    body = item["properties"]["result"]["properties"]
    body.update({key: {"type": "string"} for key in strings})
    body.update({key: {"type": ["number", "null"]} for key in ["fault_hours", "fault_pct"]})
    body.update(
        {key: {"type": "integer", "minimum": 0} for key in ["sample_count", "fault_sample_count"]}
    )
    body.update(
        applicable={"type": "boolean"},
        missing_roles={"type": "array", "items": {"type": "string"}},
        metrics={"type": "object"},
        evidence={"type": "object"},
    )
    profiles = [row["profileId"] for row in design["profiles"]]
    common = {"profileId": {"enum": profiles}, "policyId": {"const": POLICY}}
    for payload, schema in [
        ("results", {"type": "array", "items": item}),
        (
            "sourceRefusal",
            {
                "type": "object",
                "required": ["sourceType", "phase", "message"],
                "additionalProperties": False,
                "properties": {
                    "sourceType": {"type": "string"},
                    "phase": {"enum": ["original-call", "original-result-projection"]},
                    "message": {"type": "string"},
                },
            },
        ),
    ]:
        response["oneOf"].append(
            {
                "type": "object",
                "required": ["profileId", "policyId", payload],
                "additionalProperties": False,
                "properties": {**common, payload: schema},
            }
        )
    response["oneOf"].append(
        {
            "type": "object",
            "required": ["profileId", "policyId", "error"],
            "additionalProperties": False,
            "properties": {
                "profileId": {"type": ["string", "null"]},
                "policyId": {"const": POLICY},
                "error": {
                    "type": "object",
                    "required": ["code", "path", "message"],
                    "additionalProperties": False,
                    "properties": {k: {"type": "string"} for k in ["code", "path", "message"]},
                },
            },
        }
    )
    response_ref = save("spec/sensor-sweeps/v1/response.schema.json", encoded(response))
    descriptions = {
        "range": (
            "Sensor range outside declared source limits",
            "Test strict outside-band values after resolving point, role and quantity limits. Midpoint and half-width operation order is preserved; present infinity is not a healthy reading.",
        ),
        "flatline": (
            "Sensor variation below a declared elapsed-window tolerance",
            "Evaluate the elapsed trailing span, including a held sample at the cutoff. A long silence starts a fresh continuous segment; proof and quantity-specific tolerances remain independent.",
        ),
        "spike": (
            "Adjacent valid sensor jump above the declared source threshold",
            "Compare adjacent valid samples after stable clock ordering and the source silence bound. Proof eligibility and its coverage gate remain distinct from the jump threshold.",
        ),
        "stale": (
            "Unobserved sensor tails beyond the declared source silence threshold",
            "Measure missing-data tails within the declared observation interval. Staleness is independent of value constancy and motor proof, while the original all-missing early result remains unchanged.",
        ),
    }
    receipts = []
    for row in design["profiles"]:
        selected = row["id"]
        tail = selected.split("sv-")[1]
        base = "rules/openfdd/sv-" + tail
        assert not (ROOT / base / "card.yaml").exists()
        subset = []
        for case in cases:
            raw = Path(case["request"]["path"]).read_bytes()
            expected = Path(case["expected"]["path"]).read_bytes()
            assert (
                sha(raw) == case["request"]["sha256"]
                and sha(expected) == case["expected"]["sha256"]
            )
            if json.loads(raw)["ruleId"] != selected:
                continue
            casebase = base + "/profile-vectors/" + case["id"]
            request_ref = save(casebase + "/request.json", raw)
            expected_ref = save(casebase + "/expected.json", expected)
            kind = next(
                (
                    r["kind"]
                    for r in row["sourceHandSevenKinds"]
                    if case["id"] == "original44/" + r["originalHandId"]
                ),
                None,
            )
            case_ref = save(
                casebase + "/case.json",
                encoded(
                    {
                        "id": case["id"],
                        "profileId": row["profileId"],
                        "sourceHandKind": kind,
                        "scope": "Complete approved indexed source product, separate from unchanged original28 projection",
                        "provenance": case["provenance"],
                    }
                ),
            )
            subset.append(
                {
                    "caseId": case["id"],
                    "sourceHandKind": kind,
                    "case": case_ref,
                    "request": request_ref,
                    "expected": expected_ref,
                }
            )
        member = save(
            "spec/evaluation-profiles/_generated/sensor-pandas-v1/" + tail + ".json",
            encoded(
                {
                    "schemaVersion": "oba-sensor-pandas-membership-v1",
                    "profileId": row["profileId"],
                    "outputContractId": OUTPUT,
                    "authorityId": AUTHORITY,
                    "authorityIndex": authority_ref,
                    "sourcePreservation": {
                        "path": "spec/sensor-sweeps/v1/authority/original-hand28.json",
                        "sha256": design["original28Witness"]["sha256"],
                    },
                    "conformanceLevel": 2,
                    "seriesSemantics": "source-screening-booleans",
                    "sourceCommit": COMMIT,
                    "availability": "metadata_only",
                    "cases": subset,
                    "globalAdmission": False,
                }
            ),
        )
        capability = {
            "schemaVersion": "oba-profile-capability-v3",
            "profileId": row["profileId"],
            "outputContractId": OUTPUT,
            "conformanceLevel": 2,
            "seriesSemantics": "source-screening-booleans",
            "status": "not_implemented",
            "path": None,
            "authorityId": AUTHORITY,
            "membershipManifest": member,
        }
        title, teaching = descriptions[tail]
        pipeline = {
            "sourceSensorSweeps": {
                "profileId": row["profileId"],
                "policyId": POLICY,
                "sourceCommit": COMMIT,
                "outputContractId": OUTPUT,
                "outputSchema": response_ref,
                "authorityIndex": authority_ref,
                "membershipManifest": member,
                "sourceSensorAllowlist": row["sourceSensorAllowlist"],
                "everyListedRoleRequired": False,
                "unitsContract": "Literal source-declared SI/scaled-SI units, including degC, %RH, Pa, L/s and kW; no global canonical unit conversion",
                "execution": "completed-batch-pandas-product",
            }
        }
        card = {
            "id": selected,
            "family": "openfdd",
            "title": "Open-FDD pandas profile: " + title,
            "revision": 1,
            "status": "draft",
            "specVersion": (ROOT / "spec/VERSION").read_text().strip(),
            "sources": [
                {
                    "id": "openfdd-5.1.0",
                    "locator": COMMIT
                    + ":open_fdd/rules/sensor_sweep_catalog.py and cookbook_catalog.py",
                    "basis": "open-source-code",
                },
                {
                    "id": "oba-original",
                    "locator": "docs/evidence/openfdd-sensor-sweeps-source-hand-20261217; original28 hand and closed124 source/native qualification",
                    "basis": "oba-original",
                },
            ],
            "derivedFrom": ["Open-FDD " + row["sourceRuleId"] + " pandas product at16b34032"],
            "variants": [],
            "licenceNote": "Pinned Open-FDD source is MIT-attributed. This original educational explanation does not reproduce licensed guideline material.",
            "equipment": ["source-declared-supported-equipment-kind"],
            "category": "sensor",
            "applicability": {
                "operatingStates": ["Literal source proof/context and per-rule sensor allowlists"],
                "requiredGates": [
                    "Explicit declared frame/index/quantity/unit context; no single sensor role universally required"
                ],
                "limitations": "Named source profile only. All global capabilities remain unavailable. Source result states do not define a standardized classifier or global healthy-equipment verdict. Caller index and actual series clocks remain separate; no streaming or arbitrary dataframe-subclass claim.",
            },
            "roles": {"required": [], "optional": []},
            "parameters": [],
            "logic": {
                "kind": "procedural",
                "steps": [
                    teaching,
                    "Preserve source role aliases, point/quantity precedence, proof, quality and weather context.",
                    "Preserve nullable masks, completed holds and confirmation. Fault hours use the maximum per-role confirmed duration while source fault percentage retains its separate generic preoverride calculation.",
                    "Return the complete sixteen-field original result and actual indexed arrays. An approved source-origin refusal rejects the whole batch atomically.",
                ],
                "cdlReason": "No portable global/source-product streaming representation is admitted.",
            },
            "math": {
                "latex": "\\mathrm{result}=\\mathrm{SourceProduct}_{"
                + row["sourceRuleId"]
                + "}(\\mathrm{history},\\mathrm{declaredContext})",
                "symbols": [
                    {
                        "symbol": "history",
                        "meaning": "Original ordered/indexed sensor observations and declared source units; individual predicates are in the per-ID native source.",
                        "unit": "source-declared",
                    }
                ],
            },
            "pipeline": pipeline,
            "outputs": {
                "kind": "indexed-native-source-product",
                "schema": response_ref["path"],
                "outputContractId": OUTPUT,
                "conformanceLevel": 2,
            },
            "summary": teaching
            + " Educational reference screening logic, not commissioned controls.",
            "whyItMatters": "Sensor evidence helps prioritize inspection while preserving missing/proof/quality limits. A pass is not a safety or equipment-health guarantee.",
            "likelyCauses": [
                "Source-quality or sensor behavior requiring contextual investigation"
            ],
            "falsePositiveNotes": [
                "Check declared units, point association, observation clock, operating proof and source-specific thresholds before acting."
            ],
            "figures": [],
            "workedExample": row["sourceHandSevenKinds"][0]["originalHandId"],
            "implementations": {
                lang: {
                    "status": "not_implemented",
                    "path": None,
                    "expressible": False,
                    "reason": "Only separately named source-product profiles are proposed.",
                    "notes": "No global canonical contract or streaming capability is admitted.",
                }
                for lang in ["python", "rust", "sql", "r", "axon", "cdl"]
            },
            "reviewers": [],
            "nextChecks": [
                "Independent review and actual positive installed/public qualification before canonical profile admission.",
                "Close prospective integer and wider timezone data/provider boundaries without narrowing the approved source domain.",
            ],
        }
        card["implementations"]["python"]["profiles"] = {row["profileId"]: capability}
        default = encoded(card)
        save(base + "/card.yaml", default)
        positive = deepcopy(card)
        positive["implementations"]["python"]["profiles"][row["profileId"]].update(
            status="implemented", path=row["nativePath"]
        )
        target = OUT / "positive-variants" / base / "card.yaml"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(encoded(positive))
        protected = {k: v for k, v in card.items() if k not in {"implementations", "revision"}}
        receipts.append(
            {
                "id": selected,
                "canonicalBefore": "ABSENT",
                "defaultCardSha256": sha(default),
                "positiveCardSha256": sha(target.read_bytes()),
                "scientificCardSha256": sha(
                    json.dumps(protected, sort_keys=True, allow_nan=False).encode()
                ),
                "profileId": row["profileId"],
                "membership": member,
                "qualifiedCases": len(subset),
                "sevenKinds": sorted(r["kind"] for r in row["sourceHandSevenKinds"]),
            }
        )
    receipt = {
        "scope": "SOURCE_ONLY_CANONICAL_PROPOSAL_NOT_APPLIED_OR_SCHEMA_VALIDATED",
        "targetRootHead": subprocess.check_output(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True
        ).strip(),
        "originalSourceWitnesses": len(sources),
        "profiles": receipts,
        "authorityIndex": authority_ref,
        "responseSchema": response_ref,
        "globalCapabilitiesPromoted": 0,
        "nativeCalls": 0,
        "targetLevel2SourceBooleanAcceptanceRequiresRootReview": True,
    }
    (OUT / "receipt.json").write_bytes(encoded(receipt))
    print(
        json.dumps(
            {
                "profiles": 4,
                "cases": sum(r["qualifiedCases"] for r in receipts),
                "originalWitnesses": len(sources),
                "receiptSha256": sha((OUT / "receipt.json").read_bytes()),
            }
        )
    )


if __name__ == "__main__":
    main()
