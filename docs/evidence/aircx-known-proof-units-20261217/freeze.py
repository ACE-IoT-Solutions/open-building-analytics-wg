"""Two later hand-derived static controls, before either candidate probe or fix."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
BASE = ROOT / "docs/evidence/aircx-input-priority-20261216/missing-root-columns.json"
AUTHORITY = ROOT / "spec/aircx/error-contract.json"


def freeze():
    request = json.loads(BASE.read_bytes())["request"]
    request["frame"] = None
    records = []
    for name, kind, unit in [
        ("mean-speed-unit-one", "mean-speed", "1"),
        ("status-any-unit-percent", "status-any", "%"),
    ]:
        value = deepcopy(request)
        value["aircx_binding"]["proof"]["kind"] = kind
        value["aircx_binding"]["proof"]["cohort"]["unit"] = unit
        case = {
            "id": name,
            "request": value,
            "expected": {
                "error": {"code": "invalid_configuration", "path": "/binding/proof/cohort/unit"}
            },
            "basis": "The valid selector fixes its unit policy: mean-speed requires percent, status-any requires1. Invalid unit is the earliest defect; no branch with a different selector may replace it.",
        }
        path = HERE / (name + ".json")
        if path.exists():
            raise ValueError("Preserve the later first freeze")
        body = (json.dumps(case, indent=2, ensure_ascii=False) + "\n").encode()
        path.write_bytes(body)
        records.append({"id": name, "path": path.name, "sha256": hashlib.sha256(body).hexdigest()})
    index = {
        "scope": "Distinct later2 static controls; original14 and science454 unchanged",
        "sourceBeforeProbe": "12b0c819",
        "authority": str(AUTHORITY.relative_to(ROOT)),
        "authoritySha256": hashlib.sha256(AUTHORITY.read_bytes()).hexdigest(),
        "base": str(BASE.relative_to(ROOT)),
        "baseSha256": hashlib.sha256(BASE.read_bytes()).hexdigest(),
        "cases": records,
    }
    (HERE / "controls.json").write_text(json.dumps(index, indent=2) + "\n")


if __name__ == "__main__":
    freeze()
