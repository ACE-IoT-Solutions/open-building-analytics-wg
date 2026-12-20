"""The same independent case membership for matrix admission and evidence reuse."""

import json


def case_inventory(root, path, card):
    required, known = set(), set()
    if "scheduleRuntime" in card["pipeline"]:
        from conformance.schedule_runtime import decode_case

        required.update(
            decode_case(p, card["id"], root=root)["id"]
            for p in path.parent.glob("vectors/*/request.json")
        )
    for case_path in path.parent.glob("vectors/*/case.json"):
        if "resetTrim" in card["pipeline"]:
            from conformance.reset_trim import decode_case

            case = decode_case(case_path, card["id"], root=root)
            required.add(case["case_id"])
        else:
            case = json.loads(case_path.read_text())
            if case["basis"]["kind"] != "regression":
                required.add(case["id"])
        known.add(case_path.parent.name)
    if card["id"] in {f"g36.fcu.fc{i:02d}" for i in range(1, 6)}:
        from conformance.unitary_fcu import native_cases
        from conformance.unitary_fcu_scoped import cases

        required = {case["id"] for case in native_cases(root, card["id"])}
        required.update(case["id"] for case in cases(root, card["id"]))
    if any(key in card["pipeline"] for key in ("resetTrim", "scheduleRuntime")):
        known = required
    return required, known
