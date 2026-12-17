"""Hash handwritten source and unchanged independent inputs; never import an evaluator."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[3]
base = "1da27652"
out = Path(__file__).with_name("_generated") / "source-checkpoint.json"


def pin(raw):
    return sha256(raw).hexdigest()


authorities = {}
counts = {}
for number in range(1, 7):
    folder = f"rules/openfdd/econ-{number}/"
    names = (
        subprocess.check_output(["git", "ls-tree", "-r", "--name-only", base, folder], cwd=root)
        .decode()
        .splitlines()
    )
    cases = [name for name in names if name.endswith("/case.json")]
    counts[f"openfdd.econ-{number}"] = len(cases)
    for name in names:
        before = subprocess.check_output(["git", "show", f"{base}:{name}"], cwd=root)
        current = (root / name).read_bytes()
        assert before == current, name
        authorities[name] = pin(current)
assert list(counts.values()) == [49, 47, 75, 64, 58, 62]
plan = json.loads(
    (
        root / "docs/evidence/r-openfdd-economizer-schedule-plan-20261217/_generated/inventory.json"
    ).read_bytes()
)
for item in plan["retainedUpstreamSql"]:
    raw = Path(item["path"]).read_bytes()
    assert pin(raw) == item["sha256"], item["path"]
source = list((root / "packages/r/R").glob("economizer-*.R"))
source += list((root / "packages/r/R").glob("econ-*.R"))
source += [
    root / name
    for name in [
        "packages/r/R/api.R",
        "packages/r/R/openfdd_profile_public.R",
        "packages/r/R/provenance.R",
        "packages/r/conformance/economizer.R",
        "packages/r/conformance/run.R",
        "packages/r/conformance/evaluate.R",
        "packages/r/conformance/digest.R",
        "conformance/provenance.py",
    ]
]
source += list((root / "packages/r/inst/economizer").glob("*.json"))
source += list((root / "packages/r/tests/fixtures/economizer").glob("*.json"))
source += list((root / "packages/r/tests/testthat").glob("test-economizer-*.R"))
for path in source:
    if path.suffix == ".R":
        assert len(path.read_text().splitlines()) < 500, path
receipt = {
    "scope": "Source/raw-byte metadata only; NO R parse/helper/build/install/science call",
    "sourceBase": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root).decode().strip(),
    "originalAuthorityRef": base,
    "membership": counts,
    "totalIndependentCases": sum(counts.values()),
    "unchangedOriginalFiles": authorities,
    "originalSQL": plan["retainedUpstreamSql"],
    "sourceFiles": {str(path.relative_to(root)): pin(path.read_bytes()) for path in sorted(source)},
    "pending": [
        "Root source review",
        "R parsing/style/export/resource-manifest generation",
        "first installed scientific/transport/physical qualification",
        "schedule and RESET/TRIM source",
    ],
}
out.write_text(json.dumps(receipt, indent=2) + "\n")
print(
    f"PASS source closure; {sum(counts.values())} original independent cases; {len(source)} source/test/resource files; zero candidate calls"
)
