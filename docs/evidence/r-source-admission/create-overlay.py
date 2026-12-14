"""Own temporary R capability overlay; preserves every normative card/fixture byte."""
from pathlib import Path
import copy
import hashlib
import json
import shutil
import subprocess
import sys

source, target = map(Path, sys.argv[1:3])
if target.exists():
    raise SystemExit("new owned destination required")
target.mkdir()
archive = subprocess.Popen(["git", "archive", "008e42799e9fe91d997422c8c438a9df8c6f3e17"],
                           cwd=source, stdout=subprocess.PIPE)
subprocess.run(["tar", "-x", "-C", str(target)], stdin=archive.stdout, check=True)
archive.stdout.close()
if archive.wait():
    raise SystemExit("metadata snapshot archive failed")
shutil.rmtree(target / "packages/r")
shutil.copytree(source / "packages/r", target / "packages/r")
changes = []
for path in sorted((source / "rules/openfdd").glob("*/card.yaml")):
    relative = path.relative_to(source)
    original = json.loads(path.read_text())
    changed = copy.deepcopy(original)
    changed["implementations"]["r"] = {
        "status": "implemented", "version": "0.1.0",
        "path": "packages/r/R/openfdd_profile_engine.R",
        "notes": "Owned temporary public-R admission capability overlay; not authoritative catalog promotion."
    }
    check = copy.deepcopy(changed)
    check["implementations"]["r"] = original["implementations"]["r"]
    if check != original:
        raise SystemExit("normative metadata changed")
    destination = target / relative
    destination.write_text(json.dumps(changed, indent=2) + "\n")
    changes.append({"path": str(relative), "before": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "after": hashlib.sha256(destination.read_bytes()).hexdigest()})
fixtures = []
for path in sorted((source / "rules/openfdd").glob("*/vectors/*/*")):
    if path.name not in {"case.json", "input.csv", "expected.json"}:
        continue
    relative = path.relative_to(source)
    if path.read_bytes() != (target / relative).read_bytes():
        raise SystemExit("frozen source fixture changed")
    fixtures.append({"path": str(relative), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
assert len(changes) == 15 and len(fixtures) == 413 * 3
record = {"scope": "Owned temporary catalog overlay for normal conformance claims only",
          "source": str(source), "target": str(target), "changes": changes,
          "normativeFieldsChanged": 0, "sourceCaseCount": 413, "fixtures": fixtures}
(target / "r-source-overlay.json").write_text(json.dumps(record, indent=2) + "\n")
print("Temporary overlay:15 R capability objects;413 fixture triples byte-identical")
