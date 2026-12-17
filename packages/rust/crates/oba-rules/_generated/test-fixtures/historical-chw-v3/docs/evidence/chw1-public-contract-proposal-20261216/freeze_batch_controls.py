"""Independent public batch admission declarations using unchanged source group bodies."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from draft_schemas import dump  # noqa: E402


def main():
    seed = HERE / "_generated/projected-source-corpus/two-independent-equipment-groups"
    request = json.loads((seed / "request.json").read_bytes())
    expected = json.loads((seed / "expected.json").read_bytes())
    assert len(request["bindings"]) == len(expected["groups"]) == 2
    records = []

    def case(name, value, code=None, path="", wanted=None):
        folder = HERE / "_generated/batch-controls" / name
        dump(folder / "request.json", value)
        result = {
            "scope": "Frozen before public implementation/execution",
            "error": None if code is None else {"code": code, "path": path},
            "fullExpected": wanted,
        }
        dump(folder / "expected.json", result)
        records.append(
            {
                "id": name,
                "requestSha256": hashlib.sha256((folder / "request.json").read_bytes()).hexdigest(),
                "expectedSha256": hashlib.sha256(
                    (folder / "expected.json").read_bytes()
                ).hexdigest(),
            }
        )

    value = deepcopy(request)
    value["bindings"][1]["hardwareRef"] = value["bindings"][0]["hardwareRef"]
    wanted = deepcopy(expected)
    for group in wanted["groups"]:
        group["equipmentId"] = value["bindings"][0]["hardwareRef"]
    case("same-hardware-distinct-source-keys-not-merged", value, wanted=wanted)
    value = deepcopy(request)
    value["bindings"][1]["sourceEquipmentId"] = value["bindings"][0]["sourceEquipmentId"]
    case("duplicate-binding-source-key", value, "binding", "/bindings/1/sourceEquipmentId")
    value = deepcopy(request)
    value["bindings"] = []
    case("unqualified-present-key", value, "binding", "/rows/0/equipment_id")
    value = deepcopy(request)
    unused = deepcopy(value["bindings"][0])
    unused["sourceEquipmentId"] = "unused"
    unused["hardwareRef"] = "\u0085"
    value["bindings"].append(unused)
    case("invalid-unused-binding-still-refuses", value, "binding", "/bindings/2/hardwareRef")
    value = deepcopy(request)
    value["bindings"][0]["hardwareRef"] = ""
    value["rows"][1]["timestamp_utc"] = value["rows"][0]["timestamp_utc"]
    value["parameterization"]["overrides"] = {"min_dt": None}
    case("binding-before-clock-before-parameters", value, "binding", "/bindings/0/hardwareRef")
    dump(
        HERE / "_generated/batch-controls-index.json",
        {
            "status": "FROZEN BEFORE PUBLIC EXECUTION",
            "records": records,
            "sourceScientificFieldsUnchanged": True,
        },
    )


if __name__ == "__main__":
    main()
