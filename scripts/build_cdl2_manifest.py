"""Bind isolated CDL2 source, immutable hand artifacts and actual execution evidence."""

import hashlib
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from conformance.provenance import corpus_digest  # noqa: E402

PACKAGE = ROOT / "packages/cdl"
ORIGINAL = Path("/tmp/oba-cdl-admission-20261214")
ART = PACKAGE / "build/generated2-admission"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record(path):
    return {"path": str(path.relative_to(ROOT)), "sha256": sha(path)}


old = ORIGINAL / "docs/evidence/cdl-admission.json"
assert sha(old) == "b92534f57afd95071e82a213ed7907c7a200e21e7f53b36b17ca6dab2117c70b"
report = json.loads((ART / "conformance.json").read_text())
assert len(report["results"]) == 1005 and all(r["pass"] for r in report["results"])
assert report["corpusDigest"] == corpus_digest(ROOT, "cdl")
parity = json.loads((ART / "native-parity.json").read_text())
assert len(parity["cases"]) == 1005 and all(r["pass"] for r in parity["cases"])
validation = PACKAGE / "build/generated2-final2/published-cli-validation.json"
validated = json.loads(validation.read_text())
assert len(validated) == 2010
assert all(r["exitCode"] == 0 and r["diagnostics"] == [] for r in validated)
graphs = sorted((ART / "graphs").glob("*.jsonld"))
assert len(graphs) == 2010
for p in graphs:
    assert p.read_bytes() == (PACKAGE / "build/generated2-final2/graphs" / p.name).read_bytes()
source = []
for p in sorted(PACKAGE.rglob("*")):
    if not p.is_file() or set(p.relative_to(PACKAGE).parts) & {
        "target",
        "build",
        "__pycache__",
        ".pytest_cache",
    }:
        continue
    previous = ORIGINAL / p.relative_to(ROOT)
    if not previous.exists() or p.read_bytes() != previous.read_bytes():
        source.append(record(p))
for p in [Path(__file__), *sorted((ROOT / "docs/evidence").glob("cdl2-*"))]:
    if p.name != "cdl2-generation.json":
        source.append(record(p))
cards = sorted((ROOT / "rules").rglob("card.yaml"))
literals = sorted(
    p for p in (ROOT / "rules").rglob("*") if p.name in {"case.json", "input.csv", "expected.json"}
)
for p in cards + literals:
    assert p.read_bytes() == (ORIGINAL / p.relative_to(ROOT)).read_bytes()
for p in (PACKAGE / "rules").glob("*"):
    assert p.read_bytes() == (ORIGINAL / p.relative_to(ROOT)).read_bytes()
for name in [
    "src/graph.rs",
    "src/pipeline.rs",
    "src/summary.rs",
    "hand-oracles.json",
    "supplement-oracles.json",
]:
    assert (PACKAGE / name).read_bytes() == (ORIGINAL / "packages/cdl" / name).read_bytes()
checks = ART / "checks"
checks.mkdir(exist_ok=True)
logs = [
    "tests-admission",
    "msrv-admission",
    "clippy-admission",
    "python-all",
    "types",
    "validation",
    "editor",
    "probes-final",
    "defaults",
]
for name in logs:
    path = Path("/tmp") / f"oba-cdl2-{name}.log"
    shutil.copyfile(path, checks / path.name)
inventory = ART / "graph-inventory.json"
inventory.write_text(json.dumps([record(p) for p in graphs], indent=2) + "\n")
result = {
    "date": "2026-12-14",
    "status": "isolated-reviewed-by-author-awaiting-independent-peer-and-admission",
    "sourceRoot": str(ROOT),
    "priorHandbuiltCandidate": {"path": str(old), "sha256": sha(old)},
    "sourceFiles": source,
    "corpusDigest": report["corpusDigest"],
    "publishedCli": {
        "path": "/tmp/oba-cdl0-spike-20261214/cli/bin/cdl",
        "version": "0.2.0",
        "sha256": sha(Path("/tmp/oba-cdl0-spike-20261214/cli/bin/cdl")),
    },
    "actualChecks": {
        "canonicalCases": 1005,
        "exactNativeFullOutputsAndTimelines": 1005,
        "additionalPostInitialSeededLargeNativeTraces": 16,
        "preservedHandCases": 5,
        "rustTests": 18,
        "pythonTests": 25,
        "publishedCliCanonicalGraphs": 2010,
        "publishedCliDefaultGraphs": 32,
        "typeErrors": 0,
        "rust185Tests": 18,
        "clippyWarningsDenied": True,
        "reportSchemaValid": True,
        "remoteCiExecuted": False,
        "matrixPromotion": False,
        "editorProjects": 16,
        "editorActualImport": "Graph ready,852blocks,no page errors",
        "editorVisualReadability": "partial: sibling built editor glyphs clip some block headers at100%; screenshot retained; no sibling changes",
    },
    "preserved": {
        "canonicalCards": len(cards),
        "canonicalLiteralFiles": len(literals),
        "storedHandbuiltGraphs": True,
        "handOracles": True,
        "handbuiltGraphPipelineSummarySources": True,
    },
    "artifacts": {
        k: record(p)
        for k, p in {
            "report": ART / "conformance.json",
            "actualResults": ART / "results.json",
            "nativeParity": ART / "native-parity.json",
            "nativeTrace": PACKAGE / "build/generated2/native-trace.json",
            "largeProbeParity": PACKAGE / "build/generated2-probes-final/native-parity.json",
            "handResults": PACKAGE / "build/generated2-hand/results.json",
            "publishedValidation": validation,
            "defaultValidation": PACKAGE
            / "build/generated2-defaults/published-cli-validation.json",
            "graphInventory": inventory,
            "editorReceipt": PACKAGE / "build/generated2-editor/visual/receipt.json",
            "editorScreenshot": PACKAGE / "build/generated2-editor/visual/fc06-editor.png",
        }.items()
    },
    "checkLogs": [record(p) for p in sorted(checks.glob("*.log"))],
    "limits": [
        "No shared files/cards/canonical expectations/reports changed",
        "No native Python/SQL/R/Rust implementation generated or modified",
        "Profile limits and unsupported future operators remain explicit; no impossibility claims",
        "Native large probes supplement post-initial implementation and never become canonical goldens",
        "Editor structural import passed; host-renderer header clipping remains a presentation limitation",
        "No Modelica export/roundtrip, remoteCI, capability/card/matrix admission or maintainer outreach claimed",
    ],
    "admission": "Copy only sourceFiles except this generated manifest; regenerate reports/assets against current shared metadata. Do not copy stale snapshot cards or other-language reports.",
}
path = ROOT / "docs/evidence/cdl2-generation.json"
path.write_text(json.dumps(result, indent=2) + "\n")
print(sha(path))
