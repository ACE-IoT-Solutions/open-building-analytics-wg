"""Metadata/output-schema checks only; imports no implementation or oracle."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import warnings

import jsonschema

ROOT = Path("/tmp/oba-native-profiles-sql-portal-integration-20261216")
PROPOSAL = Path("/tmp/oba-sensor-python-profile-proposal-level2-20261218")


def main():
    before = json.loads((PROPOSAL / "schema/before.json").read_bytes())
    proposed = json.loads((PROPOSAL / "schema/proposed.json").read_bytes())
    store = {}
    for q in (ROOT / "spec").rglob("*.schema.json"):
        doc = json.loads(q.read_bytes())
        store["https://openbuildinganalytics.org/spec/" + str(q.relative_to(ROOT / "spec"))] = doc
        if "$id" in doc:
            store[doc["$id"]] = doc

    def validator(schema):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            resolver = jsonschema.RefResolver(
                base_uri=(ROOT / "spec").as_uri() + "/",
                referrer=schema,
                store=store,
                handlers={
                    "https": lambda uri: (_ for _ in ()).throw(
                        RuntimeError("Unknown local schema: " + uri)
                    )
                },
            )
        return jsonschema.Draft202012Validator(schema, resolver=resolver)

    old, new = validator(before), validator(proposed)
    counts = dict(existing=0, default=0, active=0, verified=0, mutations=0, expectedEnvelopes=0)
    for q in (ROOT / "rules").rglob("card.yaml"):
        card = json.loads(q.read_bytes())
        assert not list(old.iter_errors(card)), card["id"]
        assert not list(new.iter_errors(card)), card["id"]
        counts["existing"] += 1
    for q in (PROPOSAL / "postimages/rules").rglob("card.yaml"):
        card = json.loads(q.read_bytes())
        assert not list(new.iter_errors(card)), card["id"]
        counts["default"] += 1
        q = PROPOSAL / "positive-variants" / q.relative_to(PROPOSAL / "postimages")
        active = json.loads(q.read_bytes())
        assert not list(new.iter_errors(active))
        counts["active"] += 1
        profile = next(iter(active["implementations"]["python"]["profiles"]))
        verified = deepcopy(active)
        verified["implementations"]["python"]["profiles"][profile]["status"] = "verified"
        assert not list(new.iter_errors(verified))
        counts["verified"] += 1
        for tag in [
            "wrong-path",
            "wrong-member-hash",
            "wrong-output",
            "global-python",
            "global-rust",
            "wrong-source",
            "role-deleted",
            "foreign-id",
        ]:
            bad = deepcopy(active)
            child = bad["implementations"]["python"]["profiles"][profile]
            if tag == "wrong-path":
                child["path"] = (
                    "packages/python/src/open_building_analytics/sensor_sweeps/sv_other.py"
                )
            if tag == "wrong-member-hash":
                child["membershipManifest"]["sha256"] = "0" * 64
            if tag == "wrong-output":
                child["outputContractId"] = "unqualified"
            if tag == "global-python":
                bad["implementations"]["python"]["status"] = "implemented"
            if tag == "global-rust":
                bad["implementations"]["rust"]["status"] = "implemented"
            if tag == "wrong-source":
                bad["pipeline"]["sourceSensorSweeps"]["sourceCommit"] = "0" * 40
            if tag == "role-deleted":
                bad["pipeline"]["sourceSensorSweeps"]["sourceSensorAllowlist"].pop()
            if tag == "foreign-id":
                bad["id"] = "openfdd.unqualified-profile"
            assert list(new.iter_errors(bad)), (card["id"], tag)
            counts["mutations"] += 1
    response = json.loads(
        (PROPOSAL / "postimages/spec/sensor-sweeps/v1/response.schema.json").read_bytes()
    )
    response_validator = validator(response)
    for q in (PROPOSAL / "postimages/rules").rglob("expected.json"):
        assert not list(response_validator.iter_errors(json.loads(q.read_bytes()))), str(q)
        counts["expectedEnvelopes"] += 1
    result = {
        "scope": "METADATA_AND_SAVED_EXPECTED_SCHEMA_ONLY_NO_IMPLEMENTATION_CALLS",
        "counts": counts,
        "schemaSha256": hashlib.sha256(
            (PROPOSAL / "schema/proposed.json").read_bytes()
        ).hexdigest(),
        "nativeCalls": 0,
        "firstMetadataEpochsPreserved": [
            "original authority symlink-definition handling",
            "local schema URI registry setup",
            "original nested outputs fallback exclusion",
        ],
    }
    (PROPOSAL / "schema/validation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
