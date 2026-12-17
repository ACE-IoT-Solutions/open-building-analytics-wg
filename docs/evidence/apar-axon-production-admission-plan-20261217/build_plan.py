"""Freeze metadata proposals only; never import scientific evaluation."""

from pathlib import Path
import hashlib
import json
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = Path("/tmp/oba-native-profiles-sql-portal-integration-20261216")
PRIVATE = HERE.parents[2]
PROOF = Path("/tmp/oba-apar-axon-first-native-20261216")
PATH = "packages/axon/native/apar/api.axon"
NOTES = "Handwritten native Axon APAR batch kernel with explicit AHU/context binding and full batch diagnostics; current corpus-bound matrix determines verification. No streaming or field-validation claim."


def sha(b):
    return hashlib.sha256(b).hexdigest()


head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def git(name):
    return subprocess.check_output(["git", "show", f"{head}:{name}"], cwd=ROOT)


def save(name, body):
    p = HERE / "_generated" / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(body)


def dump(name, obj):
    save(name, (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode())


pins = json.loads(
    (
        PRIVATE
        / "docs/evidence/apar-axon-private-source-20261216/_generated/physical-fixtures.json"
    ).read_bytes()
)["variants"][0]["cards"]
assert len(pins) == 28
cards = []
for pin in pins:
    name = pin["path"]
    before = git(name)
    actual = (PROOF / "physical-fixtures-first/private-positive/source" / name).read_bytes()
    assert sha(before) == pin["beforeSha256"] and sha(actual) == pin["afterSha256"]
    doc = json.loads(before)
    old = doc["implementations"]["axon"]
    new = {**old, "status": "implemented", "path": PATH, "notes": NOTES}

    def block(value):
        return (
            '    "axon": ' + json.dumps(value, indent=2, ensure_ascii=True).replace("\n", "\n    ")
        ).encode()

    assert before.count(block(old)) == 1
    proposal = before.replace(block(old), block(new), 1)
    doc["implementations"]["axon"] = new
    assert json.loads(proposal) == doc
    for lane, body in [
        ("root-preimages", before),
        ("qualified-private-postimages", actual),
        ("proposed-production-postimages", proposal),
    ]:
        save(lane + "/" + name, body)
    cards.append(
        {
            "id": pin["ruleId"],
            "path": name,
            "before": sha(before),
            "actualPrivatePostimage": sha(actual),
            "proposedProductionPostimage": sha(proposal),
            "permittedPointers": [
                "/implementations/axon/status",
                "/implementations/axon/path",
                "/implementations/axon/notes",
            ],
        }
    )
paths = subprocess.check_output(
    ["git", "ls-tree", "-r", "--name-only", head, "rules"], cwd=ROOT, text=True
).splitlines()
cases = {}
for name in paths:
    if (
        "/vectors/" in name
        and name.endswith("/case.json")
        and len(name.split("/vectors/")[1].split("/")) == 2
    ):
        c = json.loads(git(name))
        cases.setdefault(name.split("/vectors/")[0], []).append(
            {"caseId": c.get("id"), "path": name, "kind": c.get("kind")}
        )
old = []
apar = []
for name in paths:
    if not name.endswith("/card.yaml"):
        continue
    c = json.loads(git(name))
    record = {
        "ruleId": c["id"],
        "family": c["family"],
        "cardPath": name,
        "cases": sorted(
            cases.get(name.removesuffix("/card.yaml"), []), key=lambda x: x["caseId"] or ""
        ),
    }
    if c["implementations"]["axon"]["status"] != "not_implemented":
        old.append(record)
    if c["id"] in {x["id"] for x in cards}:
        apar.append(record)
assert len(old) == 31 and sum(len(x["cases"]) for x in old) == 1418
assert len(apar) == 28 and sum(len(x["cases"]) for x in apar) == 351
assert all(type(c["caseId"]) is str for x in old + apar for c in x["cases"])
pairs = [(x["ruleId"], c["caseId"]) for x in old + apar for c in x["cases"]]
assert len(pairs) == len(set(pairs)) == 1769
assert all(
    {c["kind"] for c in x["cases"]}
    == {"healthy", "fault", "boundary", "missing", "gate_off", "gap", "irregular"}
    for x in apar
)
dump(
    "membership-plan.json",
    {
        "rootHead": head,
        "scope": "Metadata derivation, not runtime pass credit",
        "old31": old,
        "apar28": apar,
        "totalRules": 59,
        "totalCases": 1769,
    },
)
dump(
    "cards-plan.json",
    {
        "rootHead": head,
        "notesProposal": NOTES,
        "actualPrivatePostimagesRemainHistorical": True,
        "cards": cards,
    },
)
source = {}
for name in [
    "spec/rule-card.schema.json",
    "scripts/apar_profiles.py",
    "scripts/apar_r_custody.py",
    "scripts/schedule_runtime_metadata.py",
    "conformance/tests/reset_trim_admission_support.py",
    "rules/openfdd/chw-1/notes.md",
    "packages/r/R/apar-clock.R",
    "packages/python/src/open_building_analytics/apar/csv_ingress.py",
    "packages/rust/crates/oba-rules/src/apar/transport.rs",
    "spec/apar/README.md",
]:
    b = git(name)
    source[name] = {"bytes": len(b), "sha256": sha(b)}
artifacts = {}
for name in [
    "full351-stage-first/source/packages/axon/lib/xeto/aceiot.oba.xetolib",
    "full351-stage-first/source/packages/axon/build/library-witness.json",
    "full351-stage-first/source/packages/axon/build/apar-card-witness.json",
    "physical-fixtures-first/private-positive/source/packages/axon/lib/xeto/aceiot.oba.xetolib",
    "physical-fixtures-first/private-positive/source/packages/axon/build/apar-card-witness.json",
]:
    p = PROOF / name
    b = p.read_bytes()
    artifacts[str(p)] = {"bytes": len(b), "sha256": sha(b)}
dump(
    "consulted-custody.json",
    {
        "rootHead": head,
        "privateSourceHead": "b98c3d1e",
        "files": source,
        "actualPriorArtifacts": artifacts,
    },
)
print(
    json.dumps(
        {
            "rootHead": head,
            "cards": 28,
            "actualPostimages": 28,
            "proposedOnly": 28,
            "rules": 59,
            "cases": 1769,
        }
    )
)
