"""Proposed schema bytes only; no canonical schema/card writes or validation runs."""

from pathlib import Path
from copy import deepcopy
import hashlib
import json
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = Path("/tmp/oba-native-profiles-sql-portal-integration-20261216")
out = HERE / "_generated/joint-schema"
out.mkdir(exist_ok=True)
raw = (ROOT / "spec/rule-card.schema.json").read_bytes()
before = json.loads(raw)
after = deepcopy(before)
ids = [f"apar.r{i:02}" for i in range(1, 29)]
path = "packages/axon/native/apar/api.axon"
absent = {"properties": {"status": {"const": "not_implemented"}, "path": {"type": "null"}}}


def active(value):
    return {
        "properties": {
            "status": {"enum": ["implemented", "verified"]},
            "path": {"const": value},
            "expressible": {"const": True},
            "reason": {"type": "null"},
        }
    }


r = after["allOf"][0]["else"]["else"]["then"]["properties"]["implementations"]["properties"]
assert r["r"] == absent
r_active = active("packages/r/R/aircx-api.R")
del r_active["properties"]["reason"]
r["r"] = {"anyOf": [deepcopy(absent), r_active]}
apar = after["allOf"][0]["else"]["else"]["else"]["allOf"][1]["then"]["allOf"][0]
assert apar["if"]["properties"]["pipeline"]["required"] == ["apar"]
assert apar["then"]["properties"] == {
    "family": {"const": "apar"},
    "specVersion": {"const": "0.4.0"},
}
apar["then"]["properties"]["implementations"] = {
    "properties": {"axon": {"anyOf": [deepcopy(absent), active(path)]}}
}
reverse = {
    "if": {
        "required": ["implementations"],
        "properties": {
            "implementations": {
                "required": ["axon"],
                "properties": {
                    "axon": {"required": ["path"], "properties": {"path": {"const": path}}}
                },
            }
        },
    },
    "then": {
        "properties": {
            "id": {"enum": ids},
            "family": {"const": "apar"},
            "pipeline": {"required": ["apar"]},
        }
    },
}
after["allOf"].append(reverse)
encoded = (json.dumps(after, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
(out / "rule-card-before.json").write_bytes(raw)
(out / "rule-card-proposed.json").write_bytes(encoded)
# Preserve exact R-author proposed notes, not regenerated prose.
rproposal = Path(
    "/tmp/oba-apar-r-native-20261216/docs/evidence/aircx-r-native-20261216/_generated/combined-card-proposal"
)
for p in rproposal.rglob("*"):
    if p.is_file() and "notes" in p.name:
        target = out / "chw-notes" / p.relative_to(rproposal)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(p.read_bytes())


def sha(b):
    return hashlib.sha256(b).hexdigest()


receipt = {
    "scope": "PROPOSAL ONLY; no canonical apply/test/evaluator",
    "rootHead": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
    "beforeSha256": sha(raw),
    "proposedSha256": sha(encoded),
    "R17pointer": "/allOf/0/else/else/then/properties/implementations/properties/r",
    "APAR28pointer": "/allOf/0/else/else/else/allOf/1/then/allOf/0/then/properties/implementations/properties/axon",
    "appendedReversePathGuard": reverse,
    "R17proposalSource": "337d13dd metadata-only proposal; exact shared active alternative, Root/R peer review required",
    "projection": "Remove only exact APAR implementations node and reverse clause, restore exact R node, demand full before-document equality and before hash; no generic branch deletion",
}
(out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
# Source-only inverse equality proof, not schema validation or candidate execution.
peeled = deepcopy(after)
assert peeled["allOf"].pop() == reverse
p = peeled["allOf"][0]["else"]["else"]["else"]["allOf"][1]["then"]["allOf"][0]["then"]["properties"]
del p["implementations"]
peeled["allOf"][0]["else"]["else"]["then"]["properties"]["implementations"]["properties"]["r"] = (
    deepcopy(absent)
)
assert peeled == before
print(json.dumps(receipt)[:360])
