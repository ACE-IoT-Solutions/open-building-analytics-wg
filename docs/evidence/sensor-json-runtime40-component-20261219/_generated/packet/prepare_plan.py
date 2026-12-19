"""Prepare operation metadata only; no observer/Source module import."""

from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
INPUT = Path("/tmp/oba-sensor-json-runtime-source-precall-20261218/CONTROLS.json")
OPCODES = [
    "json_pair",
    "json_two_loads",
    "json_new_decoder",
    "float_pair",
    "float_pass",
    "struct_pair",
    "nan_dict_shared",
    "nan_dict_fresh",
    "json_pair",
    "json_pair",
    "json_pair",
    "safe_value",
    "strict_outer",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "decode",
    "tagged_integer",
    "big_key",
    "big_value",
    "big_both",
    "decode",
    "decode",
    "confirmation",
    "decode",
]


def main():
    raw = INPUT.read_bytes()
    assert (
        hashlib.sha256(raw).hexdigest()
        == "33c5c002439f567b8eabb15922fc54e60af9d7c848f13bce1bb6795612fca5e2"
    )
    controls = json.loads(raw)["controls"]
    assert len(controls) == len(OPCODES) == 40
    rows = []
    for ordinal, (control, opcode) in enumerate(zip(controls, OPCODES)):
        rows.append(
            {
                "ordinal": ordinal,
                "caseId": control["id"],
                "opcode": opcode,
                "arguments": control["action"],
                "context": control["context"],
                "expected": control["expected"],
                "assertedHandPrediction": control["assertedHandPrediction"],
                "sourceBasis": control["sourceBasis"],
            }
        )
    plan = {
        "status": "UNEXECUTED_NEW_PROSPECTIVE_CONTEXT",
        "controlsPath": str(INPUT),
        "controlsSha256": hashlib.sha256(raw).hexdigest(),
        "cases": rows,
        "policySelection": "Observe active getter after exact imports. Conditional limit rows execute only on equal actual policy; disabled0 is never installed.",
        "source40Scope": "39conditional predictions+1capture-only recursion hold; skips not passes; no historical policy binding",
        "resultPolicy": "raw arguments before materialization; every raw Result/error/warnings pickle before projection; live identity separately; stop first asserted mismatch/capture failure",
        "fddEngineCallsAllowed": False,
        "candidateImportsAllowed": False,
        "old124ReplayAllowed": False,
    }
    target = ROOT / "PLAN.json"
    target.write_text(json.dumps(plan, indent=2) + "\n")
    print(
        json.dumps(
            {
                "cases": 40,
                "planSha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                "targetCalls": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
