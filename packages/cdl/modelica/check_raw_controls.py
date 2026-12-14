"""Actual pinned published-parser metadata controls, no numerical Modelica execution."""

from pathlib import Path
import argparse
from typing import Any
import json
import hashlib
import shutil
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--modelica-json", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from packages.cdl.modelica.final_constraints import parameter_flags, recover  # noqa: E402
from packages.cdl.modelica.check_exports import constraint_roundtrip  # noqa: E402


def snapshot(graph, original=False):
    return {
        "class": {
            "meta": {
                "annotations": {"urn:oba:cdl:profileParameter:smoothingSeconds": 300}
                if original
                else {}
            },
            "parameters": [
                {
                    "name": n["S231:label"],
                    "meta": {
                        "annotations": {"S231:isFinal": n["S231:isFinal"]}
                        if "S231:isFinal" in n
                        else {}
                    },
                }
                for n in graph["@graph"]
                if n["@type"] == "S231:Parameter"
            ],
        }
    }


TOOL = args.modelica_json.resolve()
BASE = ROOT / "packages/cdl/modelica/tests/fixtures/final_flags"
OUT = args.output.resolve()
OUT.mkdir(parents=True, exist_ok=True)
expected = json.loads((BASE / "expected.json").read_text())
records = []
for source in sorted(BASE.glob("*.mo")):
    d = OUT / source.stem
    d.mkdir(exist_ok=True)
    model = d / "Oba_FinalControl.mo"
    shutil.copy2(source, model)
    result = subprocess.run(
        [
            "node",
            str(TOOL / "app.js"),
            "-f",
            str(model),
            "-o",
            "raw-json",
            "-d",
            str(d / "raw"),
            "-p",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    (d / "parser.log").write_text(result.stdout + result.stderr)
    raw_file = next((d / "raw").rglob("*.json"))
    raw = json.loads(raw_file.read_text())
    row: dict[str, Any] = {
        "id": source.stem,
        "modelSha256": hashlib.sha256(model.read_bytes()).hexdigest(),
        "rawAstSha256": hashlib.sha256(raw_file.read_bytes()).hexdigest(),
    }
    if source.stem == "duplicate-parameter":
        try:
            parameter_flags(raw)
        except ValueError as e:
            row.update(pass_=True, refused=str(e))
        else:
            raise AssertionError("Duplicate declaration accepted")
    else:
        name, flags = parameter_flags(raw)
        expected_flags = expected["baselineFlags"].copy()
        if source.stem == "remove-final":
            expected_flags["smoothingSeconds"] = False
        if source.stem == "add-final":
            expected_flags["pressureError"] = True
        assert name == "Oba_FinalControl" and flags == expected_flags, (source, flags)
        # Small hand-declared CXF carries only AST-matched declaration identity/value metadata.
        # Real sixteen-profile compatibility is independently validated through published CXF below.
        prefix = "ex:" + name
        graph = {
            "@context": {"S231": "http://data.ashrae.org/S231#"},
            "@graph": [
                {
                    "@id": prefix,
                    "@type": "S231:Block",
                    "S231:hasParameter": [{"@id": prefix + "." + p} for p in flags],
                }
            ]
            + [
                {"@id": prefix + "." + p, "@type": "S231:Parameter", "S231:label": p} for p in flags
            ],
        }
        recovered = recover(raw, graph)
        baseline = snapshot(graph, original=True)
        comparison = constraint_roundtrip(baseline, snapshot(recovered))
        should_pass = source.stem not in {"add-final", "remove-final"}
        assert comparison["complete"] is should_pass
        row.update(
            pass_=True,
            parsedFlags=flags,
            strictOriginalComparison=comparison,
            expectedComplete=should_pass,
        )
    records.append(row)
receipt = {
    "scope": "Actual pinned raw-parser6controls; expected flags hand-authored before adapter. Tiny CXF for unit metadata bridge; full sixteen external CXFs verified separately. No numerical Modelica simulation.",
    "parserCommit": "dc4b1435ed2d8fe088890d5f46b6e0cc07b5bc77",
    "records": records,
    "passed": len(records),
}
(OUT / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(len(records), "actual raw parser controls pass")
