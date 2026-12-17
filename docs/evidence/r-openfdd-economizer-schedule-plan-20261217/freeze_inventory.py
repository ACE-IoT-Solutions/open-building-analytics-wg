"""Read-only original membership/source byte inventory, no candidate imports or calls."""

from pathlib import Path
import collections
import hashlib
import json

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).parent / "_generated/inventory.json"
SLUGS = [
    *(f"econ-{i}" for i in range(1, 7)),
    "sched-1",
    "sched-247",
    "sched-motor-offhrs",
    "short-cycle",
    "reset-1",
    "trim-1",
]


def sha(body):
    return hashlib.sha256(body).hexdigest()


rows, pins = [], {}


def pin(path):
    name = path.relative_to(ROOT).as_posix()
    pins[name] = sha(path.read_bytes())


for slug in SLUGS:
    folder = ROOT / "rules/openfdd" / slug
    card = json.loads((folder / "card.yaml").read_bytes())
    assert card["id"] == "openfdd." + slug
    assert card["implementations"]["r"]["status"] == "not_implemented"
    pin(folder / "card.yaml")
    files = list(folder.glob("vectors/*/*"))
    for file in files:
        if file.is_file():
            pin(file)
    cases = sorted(folder.glob("vectors/*/case.json"))
    if slug.startswith("econ-"):
        corpus = (
            ROOT
            / "spec/profiles/openfdd-economizer-postgres-16b34032-v1/corpus-pins"
            / (slug + ".json")
        )
        manifest = json.loads(corpus.read_bytes())["cases"]
        identities = {row["id"] for row in manifest}
        assert identities == {p.parent.name for p in cases}
        for member in manifest:
            for filename, digest in member["files"].items():
                assert sha((folder / "vectors" / member["id"] / filename).read_bytes()) == digest
    elif slug in ("reset-1", "trim-1"):
        corpus = (
            ROOT / "spec/profiles/openfdd-reset-trim-pg17.12-fixed-v1" / (slug + "-corpus.json")
        )
        manifest = json.loads(corpus.read_bytes())["cases"]
        identities = {row["id"] for row in manifest}
        assert identities == {p.parent.name for p in cases}
        for member in manifest:
            assert sha((ROOT / member["path"]).read_bytes()) == member["sha256"]
    else:
        corpus = (
            ROOT
            / "spec/profiles/openfdd-schedule-runtime-pg17.12-source-v1/_generated"
            / (slug + "-corpus.json")
        )
        manifest = json.loads(corpus.read_bytes())["members"]
        identities = {row["id"] for row in manifest}
        assert identities == {p.parent.name for p in folder.glob("vectors/*/request.json")}
        for member in manifest:
            for filename, digest in member["files"].items():
                assert sha((folder / "vectors" / member["id"] / filename).read_bytes()) == digest
    assert len(identities) == len(manifest)
    pin(corpus)
    kinds = collections.Counter(json.loads(p.read_bytes())["kind"] for p in cases)
    rows.append(
        dict(
            ruleId=card["id"],
            count=len(manifest),
            kinds=dict(kinds),
            exactCaseIds=sorted(identities),
            manifest=corpus.relative_to(ROOT).as_posix(),
        )
    )

for parent in ["economizer_screening", "schedule_runtime", "reset_trim"]:
    for base in [
        "packages/python/src/open_building_analytics",
        "packages/rust/crates/oba-rules/src",
    ]:
        for path in (ROOT / base / parent).rglob("*"):
            if (
                path.is_file()
                and path.suffix in (".py", ".rs", ".json")
                and "__pycache__" not in path.parts
            ):
                pin(path)
    pin(
        ROOT
        / "conformance"
        / ("economizer.py" if parent == "economizer_screening" else parent + ".py")
    )
for pattern in ["openfdd_profile*.R", "screening*.R"]:
    for path in (ROOT / "packages/r/R").glob(pattern):
        pin(path)
for name in ["aircx-utf8.R", "aircx-json.R", "aircx-values.R"]:
    pin(ROOT / "packages/r/R" / name)
for folder in [
    "docs/evidence/openfdd-economizer-metadata-20261215/contract",
    "docs/evidence/openfdd-schedule-runtime-source-contract-20261215",
    "docs/evidence/openfdd-reset-trim-authority-20261215/_generated/hand-contract/docs",
]:
    for path in (ROOT / folder).glob("*"):
        if path.is_file() and path.suffix in (".md", ".json"):
            pin(path)
pin(ROOT / "conformance/schedule_runtime_authority.json")
# Recheck retained original upstream bytes against the existing immutable source ledger.
source = json.loads(
    (
        ROOT / "docs/evidence/openfdd-economizer-metadata-20261215/contract/source-pins.json"
    ).read_bytes()
)
source_rows = []
for record in source["members"]:
    if record.get("sourcePath", "").endswith(".sql"):
        path = Path("/tmp/oba-openfdd-source-16b34032") / record["sourcePath"]
        assert sha(path.read_bytes()) == record["sha256"]
        source_rows.append(
            dict(path=str(path), sourcePath=record["sourcePath"], sha256=record["sha256"])
        )
assert len(source_rows) == 6
assert [row["count"] for row in rows] == [49, 47, 75, 64, 58, 62, 109, 118, 147, 151, 43, 27]
OUT.write_text(
    json.dumps(
        dict(
            status="SOURCE_ONLY_NO_CANDIDATE_CALLS",
            baseline="c4a805c5",
            upstreamCommit=source["openFddCommit"],
            rules=rows,
            total=950,
            files=pins,
            retainedUpstreamSql=source_rows,
        ),
        indent=2,
    )
    + "\n"
)
print(
    "Source-only closed inventory: ECON355 + schedule525 + RESET/TRIM70 =950; six pinned SQL source files exact"
)
