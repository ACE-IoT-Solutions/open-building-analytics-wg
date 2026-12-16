"""Source-only custody checks. Does not load expected outputs or an evaluator."""
import copy
import hashlib
import json
from pathlib import Path
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
base = json.loads((HERE / "base-request.json").read_text())
controls = []
for path in sorted(HERE.glob("admission-*.json")):
    assert len(path.read_text().splitlines()) < 500
    for control in json.loads(path.read_text())["controls"]:
        request = copy.deepcopy(base)
        for patch in control["patch"]:
            parts = patch["path"].strip("/").split("/")
            target = request
            for part in parts[:-1]:
                target = target[part]
            if patch["op"] == "set":
                target[parts[-1]] = patch["value"]
            else:
                del target[parts[-1]]
        controls.append(control)
assert len(controls) == 55
assert len({control["id"] for control in controls}) == 55
for name in ("custody.json", "custody-v2.json"):
    custody = json.loads((HERE.parent / name).read_text())
    archive_path = ROOT / custody["archive"]
    assert hashlib.sha256(archive_path.read_bytes()).hexdigest() == custody["sha256"]
    with tarfile.open(archive_path) as archive:
        assert len(archive.getmembers()) == custody["members"]
        assert all("expected.json" not in item.name for item in archive)
    for record in custody.get("controlPins", []):
        assert hashlib.sha256((ROOT / record["path"]).read_bytes()).hexdigest() == record["sha256"]
print("PASS: fifty-five resolvable unique controls, authored size and immutable archive custody")
