"""Publish exact OA hand assets; metadata only, no evaluator or expected writer."""

import hashlib
import json


def assets(root):
    from conformance.minimum_oa import membership

    manifest, reference = membership(root)
    result, examples = {}, []
    for row in manifest["cases"]:
        slug = row["caseId"].removeprefix("oa1:")
        links = {}
        for kind in ("case", "request", "expected"):
            ref = row[kind]
            body = (root / ref["path"]).read_bytes()
            if hashlib.sha256(body).hexdigest() != ref["sha256"]:
                raise ValueError("OA presentation input drift")
            target = f"minimum-oa/cases/{slug}/{kind}.json"
            result[target] = body
            links[kind] = {"url": "./" + target, **ref}
        examples.append({"id": row["caseId"], "kind": row["kind"], **links})
    index = {
        "schemaVersion": "oba-minimum-oa-browser-index-v1",
        "profileId": manifest["profileId"],
        "outputContractId": manifest["outputContractId"],
        "authorityId": manifest["authorityId"],
        "conformanceLevel": 1,
        "membershipManifest": reference,
        "examples": examples,
    }
    result["minimum-oa/index.json"] = (json.dumps(index, indent=2) + "\n").encode()
    return result
