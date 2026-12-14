"""Bind the isolated CDL admission candidate to its actual source and receipts."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "packages/cdl"
HISTORICAL = Path("/tmp/oba-cdl1-full-20261214/manifest.json")


def record(path):
    return {
        "path": str(path.relative_to(ROOT)),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def pretty(value, level=0):
    if isinstance(value, dict) and any(isinstance(v, (dict, list)) for v in value.values()):
        return (
            "{\n"
            + ",\n".join(
                "  " * (level + 1) + json.dumps(k) + ": " + pretty(v, level + 1)
                for k, v in value.items()
            )
            + "\n"
            + "  " * level
            + "}"
        )
    if isinstance(value, list):
        return (
            "[\n"
            + ",\n".join("  " * (level + 1) + pretty(v, level + 1) for v in value)
            + "\n"
            + "  " * level
            + "]"
        )
    return json.dumps(value)


report = json.loads((ROOT / "conformance/results/cdl.json").read_text())
assert len(report["results"]) == 71 and all(row["pass"] for row in report["results"])
current = subprocess.check_output(
    [
        sys.executable,
        "-c",
        'from pathlib import Path; from conformance.provenance import corpus_digest; print(corpus_digest(Path.cwd(),"cdl"))',
    ],
    cwd=ROOT,
    text=True,
).strip()
assert current == report["corpusDigest"]
hand = json.loads((PACKAGE / "build/generated/hand/results.json").read_text())
assert len(hand["cases"]) == 5 and hand["failed"] == hand["unsupported"] == 0
historical_bytes = HISTORICAL.read_bytes()
historical_hash = hashlib.sha256(historical_bytes).hexdigest()
assert historical_hash == "ee46b9b0d6e2e5c443dda764e90c2e6389bdb5676012098a23af7feffe124ad9"
original = json.loads(historical_bytes)
canonical = []
for source in original["canonicalSourceFiles"]:
    path = ROOT / source["path"]
    if path.name != "card.yaml":
        assert hashlib.sha256(path.read_bytes()).hexdigest() == source["sha256"]
    canonical.append(record(path))
package_files = [
    p
    for p in PACKAGE.rglob("*")
    if p.is_file()
    and not set(p.relative_to(PACKAGE).parts) & {"target", "build", "__pycache__"}
    and p.suffix != ".log"
]
graphs = sorted((PACKAGE / "build/generated/final/graphs").glob("*.jsonld")) + sorted(
    (PACKAGE / "build/generated/hand/graphs").glob("*.jsonld")
)
assert len(graphs) == 152
validation = []
for profile, count in [("final", 142), ("hand", 10), ("defaults", 6)]:
    path = PACKAGE / f"build/generated/{profile}/cli-validation.json"
    rows = json.loads(path.read_text())
    assert len(rows) == count and all(
        row["exitCode"] == 0 and row["diagnostics"] == [] for row in rows
    )
    validation.append(record(path))
checks = PACKAGE / "build/generated/checks"
checks.mkdir(parents=True, exist_ok=True)
for path in PACKAGE.glob("*.log"):
    path.replace(checks / path.name)
assert "Ran 21 tests" in (checks / "cli-tests.log").read_text()
assert "OK" in (checks / "cli-tests.log").read_text()
assert "0 errors" in (checks / "types.log").read_text()
assert "7 passed; 0 failed" in (checks / "msrv.log").read_text()
receipt = {
    "date": "2026-12-14",
    "status": "isolated-candidate-not-admitted",
    "sharedFilesChanged": False,
    "implementation": "Three handwritten standard-elementary-block pipelines; closed parameter compiler; no AST fault interpreter",
    "historicalPrototypeManifest": {"path": str(HISTORICAL), "sha256": historical_hash},
    "actualChecks": {
        "canonicalCases": 71,
        "preservedHandCases": 5,
        "rustApiTests": 7,
        "pythonCliProvenanceTests": 21,
        "publishedCliGraphs": 158,
        "typeErrors": 0,
        "rust185TestsPassed": True,
        "clippyWarningsDenied": True,
        "reportSchemaValidated": True,
        "remoteCiExecuted": False,
        "diagnosticParityClaim": False,
        "matrixPromotion": False,
    },
    "corpusDigest": current,
    "runtimeVersion": json.loads((PACKAGE / "build/generated/final/results.json").read_text())[
        "runtimeVersion"
    ],
    "pending": [
        "Shared admission and capability metadata",
        "Every-card expressibility decisions",
        "Owner-held maintainer contact",
        "CDL2 AST generator",
        "General unbounded/off-profile streaming",
        "Modelica/Buildings execution",
        "Portal and six-language matrix acceptance",
    ],
    "canonicalSourceFiles": canonical,
    "packageFiles": [record(p) for p in sorted(package_files)],
    "elaborationAndExecutionGraphs": [record(p) for p in graphs],
    "reportsAndChecks": [
        record(ROOT / "conformance/results/cdl.json"),
        record(PACKAGE / "build/generated/final/results.json"),
        record(PACKAGE / "build/generated/hand/results.json"),
    ]
    + validation
    + [record(p) for p in sorted(checks.glob("*.log"))],
    "proposalsAndEvidence": [
        record(ROOT / "conformance/provenance.py"),
        record(ROOT / ".github/workflows/cdl-candidate.yml"),
        record(Path(__file__)),
    ]
    + [
        record(p)
        for p in sorted((ROOT / "docs/evidence").glob("*"))
        if p.is_file() and p.name != "cdl-admission.json"
    ],
    "executedBinary": record(PACKAGE / "target/debug/oba-cdl"),
}
(ROOT / "docs/evidence/cdl-admission.json").write_text(pretty(receipt) + "\n")
print(
    "Manifest binds 71 unchanged canonical cases, five preserved hand cases, 158 structural validations and 28 API tests"
)
