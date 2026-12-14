"""Actual export CLI metadata refusals; hand contracts predate import normalization."""

from pathlib import Path
from copy import deepcopy
import argparse
import json
import subprocess
import hashlib

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--exporter", type=Path, required=True)
parser.add_argument("--compatible", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
ROOT = Path(__file__).resolve().parents[3]
EXPORTER = args.exporter.resolve()
OUTPUT = args.output.resolve()
OUTPUT.mkdir(parents=True, exist_ok=True)
base = json.loads((ROOT / "packages/cdl/rules/g36.mzvav.fc01.jsonld").read_text())
rootid = base["ace:rootBlock"]["@id"]
classid = next(x["@type"] for x in base["@graph"] if x["@id"] == rootid)


def node(g, name):
    return next(x for x in g["@graph"] if x["@id"] == name)


def root(g):
    return node(g, rootid)


values = []


def add(name, g, ok=False):
    values.append((name, g, ok))


compat = json.loads(args.compatible.read_text())
add("actual-imported-positive", compat, True)
add("malformed-null", None)
g = deepcopy(base)
node(g, rootid + ".pressureError")["S231:value"] = 26.0
add("nondefault-root-binding", g)
g = deepcopy(base)
root(g)["S231:hasParameter"] = root(g)["S231:hasParameter"][:1]
add("partial-root-bindings", g)
g = deepcopy(base)
root(g)["S231:hasParameter"].append(deepcopy(root(g)["S231:hasParameter"][0]))
add("duplicate-root-binding-ref", g)
g = deepcopy(base)
param = node(g, rootid + ".pressureError")
param["@id"] = rootid + ".unknown"
for item in root(g)["S231:hasParameter"]:
    if item["@id"] == rootid + ".pressureError":
        item["@id"] = rootid + ".unknown"
add("unknown-root-binding", g)
g = deepcopy(base)
node(g, classid + ".smoothingSeconds")["S231:isFinal"] = False
add("contradictory-final-profile-lock", g)
g = deepcopy(compat)
next(x for x in g["@graph"] if x["@id"].endswith(".pressureError"))["S231:isFinal"] = "true"
add("nonboolean-final", g)
g = deepcopy(base)
for id in [classid + ".pressureError", rootid + ".pressureError"]:
    n = node(g, id)
    n["S231:value"] = 2**53 + 1
    n.pop("S231:min", None)
    n.pop("S231:max", None)
add("large-integer-default", g)
g = deepcopy(base)
node(g, rootid + ".pressureError")["S231:value"] = 25.000000000000004
add("one-ulp-root-mismatch", g)
records = []
for name, graph, expected in values:
    d = OUTPUT / name
    d.mkdir(exist_ok=True)
    source = d / "source.jsonld"
    source.write_text(json.dumps(graph, indent=2) + "\n")
    out = d / "output.mo"
    out.write_text("unchanged-marker\n")
    p = subprocess.run(
        [str(EXPORTER), "--reexport", str(source), str(out)], capture_output=True, text=True
    )
    (d / "stderr.log").write_text(p.stderr)
    if expected:
        assert p.returncode == 0, (name, p.stderr)
        text = out.read_text()
        assert (
            "  parameter Real pressureError" in text
            and "  final parameter Real smoothingSeconds" in text
        )
    else:
        if p.returncode == 0:
            records.append({"id": name, "unexpectedAccepted": True})
            continue
        assert out.read_text() == "unchanged-marker\n"
    records.append(
        {
            "id": name,
            "pass": True,
            "expectedSuccess": expected,
            "exit": p.returncode,
            "sourceSha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "stderr": p.stderr.strip(),
        }
    )
r = {
    "scope": "Actual explicit--reexport metadata/transport CLI controls, no numerical Modelica/FDD execution",
    "binarySha256": hashlib.sha256(EXPORTER.read_bytes()).hexdigest(),
    "records": records,
    "passed": sum(x.get("pass", False) for x in records),
    "total": len(records),
}
(OUTPUT / "receipt.json").write_text(json.dumps(r, indent=2) + "\n")
print(json.dumps(r, indent=2))

assert r["passed"] == r["total"], "A hand-authored export control failed"
