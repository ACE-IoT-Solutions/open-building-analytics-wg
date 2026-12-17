"""Materialize reviewed metadata and copy independent source bytes; no evaluator import."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
from typing import Any

from scripts.chilled_water.schema_migration import (
    LANGUAGES,
    PROFILE,
    RULE,
    OUTPUT,
    canonical,
    migrate,
)

ROOT = Path(__file__).resolve().parents[2]
PLAN = Path("docs/plans/chw1-spec06-migration-20261216")
EVIDENCE = Path("docs/evidence/chw1-spec06-metadata-20261216/_generated")
PACKET = Path("docs/evidence/chw1-public-contract-proposal-20261216")
PRIVATE = Path("docs/evidence/chw1-private-native-20261216/_generated/source-observations")
MANIFEST = "spec/evaluation-profiles/_generated/chw1-aggregate-v1.json"


def encode(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()


def sha(body):
    return hashlib.sha256(body).hexdigest()


def write(path, value):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(encode(value))


def reference(path, root=ROOT):
    return {"path": str(path), "sha256": sha((root / path).read_bytes())}


def case_metadata(slug, kind, expected, root=ROOT) -> dict[str, Any]:
    folder = PRIVATE / slug
    return {
        "id": slug,
        "ruleId": RULE,
        "profileId": PROFILE,
        "kind": kind,
        "level": 1,
        "resultKind": "diagnostic" if "error" in expected else "aggregate",
        "comparison": "complete-envelope",
        "basis": {
            "kind": "oba-original-source-diagnostic-projection"
            if "error" in expected
            else "hand-and-source-oracle",
            "source": "openfdd-5.1.0",
            "locator": "Exact frozen CHW-1 source observation: "
            + slug
            + "; outer binding/public diagnostic prose are explicit original projections.",
            "originalHand": reference(folder / "frozen-input-and-expectation.json", root),
            "sourceEvidence": reference(folder / "actual-original-source.json", root),
            "publicProjection": reference(
                PACKET / "_generated/projected-source-corpus" / slug / "expected.json", root
            ),
        },
    }


def closed(props, required=None):
    return {
        "type": "object",
        "properties": props,
        "required": list(props) if required is None else required,
        "additionalProperties": False,
    }


def add_schemas():
    for path in (ROOT / PACKET / "schema-draft").glob("*.json"):
        value = json.loads(path.read_bytes())
        value["$id"] = "https://openbuildinganalytics.org/spec/chw-low-delta/v1/" + path.name
        value["title"] = "CHW-1 exact aggregate " + path.stem.removesuffix(".schema") + " v1"
        value["description"] = (
            "Exact explicit CHW-1 profile; semantic identity/clock/kind/unit/closure checks are mandatory. Aggregate Level1, no supplied state or controls."
        )
        write(Path("spec/chw-low-delta/v1") / path.name, value)
    ref = closed(
        {
            "path": {"type": "string", "minLength": 1},
            "sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"},
        }
    )
    basis = closed(
        {
            "kind": {
                "enum": ["hand-and-source-oracle", "oba-original-source-diagnostic-projection"]
            },
            "source": {"const": "openfdd-5.1.0"},
            "locator": {"type": "string", "minLength": 1},
            "originalHand": ref,
            "sourceEvidence": ref,
            "publicProjection": ref,
        }
    )
    schema = closed(
        {
            "id": {"type": "string", "minLength": 1},
            "ruleId": {"const": RULE},
            "profileId": {"const": PROFILE},
            "kind": {
                "enum": ["healthy", "fault", "boundary", "missing", "gate_off", "gap", "irregular"]
            },
            "level": {"const": 1},
            "resultKind": {"enum": ["aggregate", "diagnostic"]},
            "comparison": {"const": "complete-envelope"},
            "basis": basis,
        }
    )
    schema.update(
        {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "$id": "https://openbuildinganalytics.org/spec/chw-low-delta/v1/case.schema.json",
            "title": "CHW-1 closed source projection case v1",
        }
    )
    write("spec/chw-low-delta/v1/case.schema.json", schema)
    amended = json.loads(
        (
            ROOT / "docs/evidence/chw1-public-facade-development-20261216/roles-amended.json"
        ).read_bytes()
    )
    write(
        "spec/chw-low-delta/v1/role-bindings.json",
        {
            "profileId": PROFILE,
            "sourceCommit": "16b34032255f76fc4ff527c094c1b63f6f7085bd",
            "records": amended["roles"],
            "witness": amended["amendment"]["upstreamWitness"],
            "canonicalIdsAreNotSourceJsonKeys": True,
        },
    )


def materialize():
    protected = ROOT / EVIDENCE / "preimages"
    if protected.exists():
        raise ValueError("Preserve initial metadata materialization before another attempt")
    originals = [
        "spec/rule-card.schema.json",
        "spec/roles/oba-roles.json",
        "spec/VERSION",
        "spec/compatibility.json",
        "spec/evaluation-profiles/registry.json",
    ]
    before = {}
    for name in originals:
        body = (ROOT / name).read_bytes()
        target = protected / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
        before[name] = sha(body)
    old_schema = json.loads((ROOT / originals[0]).read_bytes())
    new_schema = migrate(old_schema, ROOT)
    (ROOT / originals[0]).write_text(
        json.dumps(new_schema, separators=(",", ":"), ensure_ascii=False) + "\n"
    )
    write(
        EVIDENCE / "schema-pins.json",
        {"before": canonical(old_schema), "after": canonical(new_schema)},
    )
    roles = json.loads((ROOT / originals[1]).read_bytes())
    recipe = json.loads((ROOT / PLAN / "roles-registration.json").read_bytes())
    old_names = {row["name"] for row in roles["roles"]}
    for row in recipe["records"]:
        if row["name"] in old_names:
            raise ValueError("Canonical role collision")
        value = deepcopy(recipe["common"])
        value.update(row)
        value["grounding"] = "oba:" + row["name"]
        roles["roles"].append(value)
    # Preserve every existing role record's bytes, inserting only the new suffix.
    body = (ROOT / originals[1]).read_bytes()
    position = body.rfind(b"\n  ]")
    assert position >= 0
    additions = b",\n" + b",\n".join(
        b"    " + json.dumps(row, ensure_ascii=False, allow_nan=False).encode()
        for row in roles["roles"][-9:]
    )
    (ROOT / originals[1]).write_bytes(body[:position] + additions + body[position:])
    assert json.loads((ROOT / originals[1]).read_bytes()) == roles
    (ROOT / "spec/VERSION").write_text("0.6.0\n")
    compatibility = json.loads((ROOT / originals[3]).read_bytes())
    compatibility["current"] = compatibility["metadataCurrent"] = "0.6.0"
    compatibility["readableCardVersions"].append("0.6.0")
    compatibility["sourceProfileVersions"][PROFILE] = "0.6.0"
    compatibility["chilledWaterProfiles"] = {
        PROFILE: {"metadataVersion": "0.6.0", "outputLevel": 1, "nativeImplementations": []}
    }
    write(originals[3], compatibility)
    add_schemas()
    records = json.loads((ROOT / PACKET / "_generated/projected-source-index.json").read_bytes())[
        "records"
    ]
    members, preserved = [], {}
    for item in records:
        slug = item["caseId"]
        source = PACKET / "_generated/projected-source-corpus" / slug
        folder = Path("rules/openfdd/chw-1/native-vectors") / slug
        for name in ["request", "expected"]:
            target = ROOT / folder / (name + ".json")
            target.parent.mkdir(parents=True, exist_ok=True)
            body = (ROOT / source / (name + ".json")).read_bytes()
            target.write_bytes(body)
            assert sha(body) == item[name + "Sha256"]
        expected = json.loads((ROOT / folder / "expected.json").read_bytes())
        case = case_metadata(slug, item["kind"], expected)
        write(folder / "case.json", case)
        members.append(
            {
                "ruleId": RULE,
                "caseId": slug,
                "kind": item["kind"],
                **{
                    name: reference(folder / (name + ".json"))
                    for name in ["case", "request", "expected"]
                },
            }
        )
        for ref in case["basis"].values():
            if isinstance(ref, dict):
                preserved[ref["path"]] = ref["sha256"]
    for path in (ROOT / PRIVATE).rglob("*.json"):
        preserved[path.relative_to(ROOT).as_posix()] = sha(path.read_bytes())
    freeze = json.loads((ROOT / PACKET / "_generated/freeze.json").read_bytes())
    for item in freeze["files"]:
        preserved[(PACKET / item["path"]).as_posix()] = item["sha256"]
    for name in [
        "docs/evidence/oa1-hand-authority-20261216/_generated/source-pins.json",
        "docs/evidence/chw1-source-hand-authority-20261216/_generated/source-pins.json",
    ]:
        packet = json.loads((ROOT / name).read_bytes())
        preserved[name] = sha((ROOT / name).read_bytes())
        for item in packet.get("files", packet.get("supplement", [])):
            preserved[item["path"]] = item["sha256"]
    for name in ["ROLE-AMENDMENT.md", "role-kind-audit.json", "roles-amended.json"]:
        path = Path("docs/evidence/chw1-public-facade-development-20261216") / name
        preserved[path.as_posix()] = sha((ROOT / path).read_bytes())
    for path, digest in preserved.items():
        assert sha((ROOT / path).read_bytes()) == digest, path
    write(
        EVIDENCE / "preservation.json",
        {
            "profileId": PROFILE,
            "originalSourceObservations": 67,
            "publicCompleteCases": 66,
            "files": [
                {"path": path, "sha256": digest} for path, digest in sorted(preserved.items())
            ],
        },
    )
    manifest = {
        "schemaVersion": "oba-profile-membership-v2",
        "profileId": PROFILE,
        "transportId": "oba-openfdd-chw-low-dt-json-v1",
        "authorityId": "oba-openfdd-chw-low-dt-hand-source-20261216",
        "outputContractId": OUTPUT,
        "conformanceLevel": 1,
        "family": "openfdd",
        "availability": "metadata_only",
        "sourcePreservation": reference(EVIDENCE / "preservation.json"),
        "cases": members,
    }
    write(MANIFEST, manifest)
    ref = reference(Path(MANIFEST))
    card = json.loads((ROOT / PLAN / "card-definition.json").read_bytes())
    template = json.loads((ROOT / PLAN / "capability-record-plan.json").read_bytes())
    card["implementations"] = {}
    for language in LANGUAGES:
        global_record = deepcopy(template["globalRecordForEveryLanguage"])
        profile = deepcopy(template["profileRecordForEveryLanguage"])
        del profile["membershipManifestPath"]
        profile["membershipManifest"] = ref
        global_record["profiles"] = {PROFILE: profile}
        card["implementations"][language] = global_record
    write("rules/openfdd/chw-1/card.yaml", card)
    registry = json.loads((ROOT / originals[4]).read_bytes())
    assert PROFILE not in registry["profiles"]
    registry["profiles"][PROFILE] = ref
    write(originals[4], registry)
    write(
        EVIDENCE / "materialization-ledger.json",
        {
            "baseline": "2f750d87",
            "noEvaluatorsExecuted": True,
            "originalPreimageBytes": before,
            "newSchemaCanonical": canonical(new_schema),
            "literalCasesCopied": 66,
            "preservedAuthorityFiles": len(preserved),
            "allGlobalAndProfileLanguagesNIM": True,
        },
    )


if __name__ == "__main__":
    materialize()
