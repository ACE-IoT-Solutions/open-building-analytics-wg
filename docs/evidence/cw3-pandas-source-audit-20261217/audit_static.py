"""Inspect saved source AST calls; never import upstream or its dependencies."""

import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).parent
UP = ROOT / "_generated" / "upstream"
pins = json.loads((ROOT / "_generated" / "source-pins.json").read_bytes())
findings = {"seterr": [], "errstate": [], "sorts": [], "inplaceTrue": []}
python_count = 0
for relative, pin in pins.items():
    path = ROOT / "_generated" / pin["path"]
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == pin["sha256"]
    assert len(raw) == pin["bytes"]
    if not relative.endswith(".py"):
        continue
    python_count += 1
    tree = ast.parse(raw.decode("utf-8-sig"))
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = ast.unparse(node.func)
        item = {"path": relative, "line": node.lineno, "call": ast.unparse(node)}
        tail = name.rsplit(".", 1)[-1]
        if tail in {"seterr", "errstate"}:
            findings[tail].append(item)
        if tail in {"sort_index", "sort_values", "sorted", "sort"}:
            findings["sorts"].append(item)
        if any(
            key.arg == "inplace" and isinstance(key.value, ast.Constant) and key.value.value is True
            for key in node.keywords
        ):
            findings["inplaceTrue"].append(item)
output = {
    "scope": "saved pinned source AST only; no runtime attribution",
    "blobsVerified": len(pins),
    "pythonModules": python_count,
    "calls": findings,
    "evaluatorsCalled": 0,
}
(ROOT / "_generated" / "static-calls.json").write_text(json.dumps(output, indent=2) + "\n")
print(
    json.dumps(
        {
            "blobsVerified": len(pins),
            "pythonModules": python_count,
            "counts": {key: len(value) for key, value in findings.items()},
            "evaluatorsCalled": 0,
        }
    )
)
