"""Transport-only FIRST actor; imports no native package or detector."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--controls", type=Path, required=True)
    parser.add_argument("--extras", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--extras-only", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    assert sys.get_int_max_str_digits() == 4300
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization == 0
    spec = importlib.util.spec_from_file_location("owned_transport_proposal", args.source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    controls = json.loads(args.controls.read_bytes())["cases"]
    extras = json.loads(args.extras.read_bytes())["cases"]
    controls = extras if args.extras_only else controls + extras
    count = 0
    with (args.out / "actual-first.jsonl").open("x") as ledger:
        for row in controls:
            identifier = row["id"]
            actual = dict(id=identifier)
            if "arithmetic" in row:
                token = row["inputUtf8"]
                value = module.parse_integer(token)
                canonical = module.integer_text(value)
                actual.update(integerHex=hex(value), canonical=canonical)
                expected = 10 ** (len(token.lstrip("-")) - 1) + 7
                if token.startswith("-"):
                    expected = -expected

                def check():
                    return (
                        value == expected and canonical == row["expected"]["ownedCanonicalDecimal"]
                    )
            elif identifier.startswith("fingerprint-index"):
                value = module.parse_integer(row["integerTag"]["decimal"])
                encoded = module.json_text(
                    dict(rule_id="SV-RANGE", params=dict(unused_integer=value), gates=True),
                    sort_keys=True,
                )
                index = dict(kind="integer", decimal=module.integer_text(value))
                digest = hashlib.sha1(encoded.encode("ascii")).hexdigest()
                actual.update(
                    index=index,
                    fingerprintJson=encoded,
                    fingerprintSha1Full=digest,
                    fingerprintSha1First12=digest[:12],
                )

                def check():
                    return (
                        index == row["expectedIndexScalar"]
                        and encoded == row["expectedFingerprintJson"]
                        and digest == row["expectedFingerprintSha1Full"]
                        and digest[:12] == row["expectedFingerprintSha1First12"]
                    )
            elif identifier == "float-minus-zero":
                value = float(row["inputUtf8"])
                actual.update(bits=struct.pack(">d", value).hex(), json=module.json_text(value))

                def check():
                    return actual["bits"] == row["expected"]["bits"] and actual["json"] == "-0.0"
            elif identifier == "malformed-leading-zero-tag":
                try:
                    module.parse_integer(row["integerTag"]["decimal"])
                    actual["exception"] = None
                except ValueError as error:
                    actual["exception"] = type(error).__name__

                def check():
                    return actual["exception"] == "ValueError"
            elif identifier == "ordinary-layout":
                value = {"z": "\x00😀", "a": [-0.0, 0, True, None]}
                actual["json"] = module.json_text(value, sort_keys=True)

                def check():
                    return actual["json"] == row["expectedJson"]
            elif identifier == "bool-is-not-integer":
                try:
                    module.integer_text(True)
                    actual["exception"] = None
                except TypeError as error:
                    actual["exception"] = type(error).__name__

                def check():
                    return actual["exception"] == "TypeError"
            elif identifier == "strict-json-nonfinite":
                try:
                    module.json_text(float("inf"), allow_nan=False)
                    actual["exception"] = None
                except ValueError as error:
                    actual["exception"] = type(error).__name__

                def check():
                    return actual["exception"] == "ValueError"
            else:
                token = row["inputUtf8"]
                value = module.parse_integer(token)
                actual.update(integerHex=hex(value), canonical=module.integer_text(value))
                expected = row.get("expected", {}).get(
                    "ownedCanonicalDecimal", row.get("expectedCanonical")
                )

                def check():
                    return actual["canonical"] == expected

            ledger.write(json.dumps(actual) + "\n")
            ledger.flush()
            assert check(), identifier
            assert sys.get_int_max_str_digits() == 4300
            count += 1
    assert not any(name.startswith(("open_fdd", "open_building_analytics")) for name in sys.modules)
    (args.out / "complete.json").write_text(
        json.dumps(
            dict(
                comparisons=count,
                hostDecimalLimitBefore=4300,
                hostDecimalLimitAfter=sys.get_int_max_str_digits(),
                detectorCalls=0,
                nativeWiring=False,
                scientificParityClaim=False,
            ),
            indent=2,
        )
        + "\n"
    )
    print(
        json.dumps(
            dict(comparisons=count, detectorCalls=0, hostDecimalLimit=sys.get_int_max_str_digits())
        )
    )


if __name__ == "__main__":
    main()
