"""Supplemental transport witnesses from the pinned independently installed Python SDK."""

import argparse
import hashlib
import json
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    import open_building_analytics as oba
    from open_building_analytics.unitary_szvav.public import evaluate_request

    module = Path(oba.__file__).resolve()
    assert module.is_relative_to(Path(sys.prefix).resolve())
    witness = next(c for c in json.loads(args.inputs.read_bytes()) if c["id"] == "fc02-healthy")
    original = witness["request"]
    requests = [
        ("empty", ""),
        ("syntax", "{"),
        ("null", "null"),
        ("array", "[]"),
        ("bool", "true"),
        ("nan", "NaN"),
        ("infinity", "Infinity"),
        ("trailing", original + "x"),
        ("root-duplicate", original.replace("{", '{"transportId":"other",', 1)),
        (
            "nested-escaped-duplicate",
            original.replace('"column": "proof"', '"col\\u0075mn": "proof", "column": "proof"', 1),
        ),
        (
            "parameter-duplicate",
            original.replace(
                '"modeDelaySeconds": 0', '"modeDelaySeconds": 0, "modeDelaySeconds": 0', 1
            ),
        ),
        ("unknown-root", original.replace("{", '{"state":[],', 1)),
        ("wrong-transport", original.replace("oba-unitary-szvav-json-v1", "other", 1)),
        ("wrong-policy", original.replace("oba-g36-fcu-sz-60s-v1", "other", 1)),
        ("wrong-hardware", original.replace('"hardwareId": "hand-sz"', '"hardwareId": "other"', 1)),
    ]
    for lexeme in ["-0", "-0.0", "-1e-400", "0e0", "1e400", "1.0", "true", '"0"', "null"]:
        requests.append(
            (
                "mode-" + lexeme,
                original.replace('"modeDelaySeconds": 0', '"modeDelaySeconds": ' + lexeme, 1),
            )
        )
    records = []
    for label, raw in requests:
        if label not in {"empty", "syntax", "null", "array", "bool", "nan", "infinity"}:
            assert raw != original, label
        expected = evaluate_request(witness["ruleId"], raw)
        records.append(dict(id=label, ruleId=witness["ruleId"], request=raw, expected=expected))
    args.out.write_text(
        json.dumps(
            dict(
                scope="supplemental transport; independent installed Python 0381, separate from hand253",
                installedModule=str(module),
                installedModuleSha256=hashlib.sha256(module.read_bytes()).hexdigest(),
                records=records,
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
