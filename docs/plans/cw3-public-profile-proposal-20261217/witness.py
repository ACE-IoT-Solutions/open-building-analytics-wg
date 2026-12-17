"""Read frozen CW3 source/hand/private evidence only; no detector execution."""

from pathlib import Path
from collections import Counter
import hashlib
import json
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).parent / "_generated"
UP = Path("/tmp/oba-openfdd-source")
INTEGRATION = Path("/tmp/oba-native-profiles-sql-portal-integration-20261216")
SOURCE = ROOT / "docs/evidence/cw3-source-intake-20261216"
PRIVATE = ROOT / "docs/evidence/cw3-private-native-20261216"
COMMIT = "16b34032255f76fc4ff527c094c1b63f6f7085bd"
pins = {}


def sha(body):
    return hashlib.sha256(body).hexdigest()


def read(path):
    raw = path.read_bytes()
    pins[str(path.relative_to(ROOT))] = {"sha256": sha(raw), "bytes": len(raw)}
    return raw


def load(path):
    return json.loads(read(path))


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


originals = load(SOURCE / "source-pins.json")
assert originals["sourceCommit"] == COMMIT and len(originals["files"]) == 14
for row in originals["files"]:
    local = read(SOURCE / row["path"])
    git = subprocess.check_output(["git", "-C", str(UP), "show", COMMIT + ":" + row["sourcePath"]])
    assert local == git and sha(local) == row["sha256"]
hand = load(SOURCE / "hand-index.json")["records"]
observed = load(SOURCE / "_generated/source-observations/index.json")["records"]
assert len(hand) == len(observed) == 68
keys = lambda rows: [(row["ruleId"], row["id"]) for row in rows]
assert len(set(keys(hand))) == 68 and keys(hand) == keys(observed)
for row in hand + observed:
    assert sha(read(SOURCE / row["path"])) == row["sha256"]
counts = Counter((row["ruleId"], row["kind"]) for row in hand)
minimum = {"healthy", "fault", "boundary", "missing", "gate_off", "gap", "irregular"}
for identity in ["CW-APR-1", "CW-FAN-1", "CW-OPT-1"]:
    assert {kind for (rule, kind), count in counts.items() if rule == identity} == minimum
archives = []
for prefix in ["", "boundary-"]:
    members = load(PRIVATE / ("_generated/" + prefix + "members.json"))
    archive = PRIVATE / ("_generated/" + prefix + "proof.tar.gz")
    body = read(archive)
    receipt = load(
        PRIVATE / ("_generated/" + ("boundary-receipt" if prefix else "receipt") + ".json")
    )
    assert sha(body) == receipt["archiveSha256"] and len(body) == receipt["archiveBytes"]
    index = {row["path"]: row for row in members}
    assert len(index) == len(members) == receipt["members"]
    seen = set()
    source_controls = []
    with tarfile.open(archive, "r:gz") as tar:
        for entry in tar:
            assert not Path(entry.name).is_absolute() and ".." not in Path(entry.name).parts
            if entry.isdir():
                continue
            assert entry.isfile() and entry.name not in seen
            seen.add(entry.name)
            row = index[entry.name]
            raw = tar.extractfile(entry).read()
            assert len(raw) == row["bytes"] and sha(raw) == row["sha256"]
            if entry.name.endswith("/frozen-input-and-hand.json"):
                source_controls.append({"archiveMember": entry.name, "sha256": sha(raw)})
    assert seen == set(index)
    archives.append(
        {
            "path": str(archive.relative_to(ROOT)),
            "sha256": sha(body),
            "members": len(index),
            "laterOriginalControlLocators": source_controls,
        }
    )
assert len(archives[1]["laterOriginalControlLocators"]) == 5
private_sources = []
for folder, suffix in [
    ("packages/python/src/open_building_analytics/_cw3_candidate", ".py"),
    ("packages/rust/crates/oba-rules/src/cw3_candidate", ".rs"),
]:
    for file in sorted((ROOT / folder).glob("*" + suffix)):
        raw = read(file)
        assert (INTEGRATION / file.relative_to(ROOT)).read_bytes() == raw
        private_sources.append(str(file.relative_to(ROOT)))
assert len(private_sources) == 7
for path in [
    "docs/plans/02-rule-catalog.md",
    "docs/plans/01-rule-spec-and-conformance.md",
    "docs/plans/04-python-rust-sql.md",
    "spec/README.md",
    "spec/VERSION",
    "spec/rule-card.schema.json",
    "spec/roles/oba-roles.json",
    "spec/roles/upstream/openfdd-roles.json",
    "spec/evaluation-profiles/registry.json",
    "spec/chw-low-delta/v1/request.schema.json",
    "spec/chw-low-delta/v1/response.schema.json",
    "spec/minimum-oa/v1/request.schema.json",
    "spec/minimum-oa/v1/response.schema.json",
    "docs/evidence/cw3-source-intake-20261216/ROLE-INTAKE.md",
    "docs/evidence/cw3-private-native-20261216/README.md",
]:
    read(ROOT / path)
assert not any(
    (ROOT / f"rules/openfdd/{name}/card.yaml").exists()
    for name in ["cw-apr-1", "cw-fan-1", "cw-opt-1"]
)
summary = {
    "scope": "source/hand/proposal inspection only; no new expectations or evaluation",
    "sourceCommit": COMMIT,
    "originalFiles": 14,
    "originalHandCases": 68,
    "originalRawObservations": 68,
    "laterOriginalControlsSeparateEpoch": 5,
    "sevenKindsEach": True,
    "kindCounts": {
        rule: {kind: counts[rule, kind] for kind in sorted(minimum)}
        for rule in sorted({row["ruleId"] for row in hand})
    },
    "privateSourcesEqualCurrentRoot": private_sources,
    "archives": archives,
    "futureAuthority": "not materialized; member count/digest must be frozen after approved complete public resources",
    "currentGlobalCards": "CW3 absent; no capability admission",
    "rootHeadObserved": subprocess.check_output(
        ["git", "-C", str(INTEGRATION), "rev-parse", "HEAD"], text=True
    ).strip(),
}
save("witness-summary.json", summary)
save("existing-pins.json", pins)
print(
    json.dumps(
        {key: value for key, value in summary.items() if key not in ["kindCounts", "archives"]},
        indent=2,
    )
)
