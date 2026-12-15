"""Check the extracted, installed CLI without runtime access to a checkout."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    sys.path.insert(0, str(ROOT))
    from scripts.rust_package.compare import exact, output_field

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--installed", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    destination = args.out.resolve()
    destination.mkdir(parents=True, exist_ok=False)
    binary = args.installed.resolve()

    def invoke(*command: str) -> dict | list:
        result = subprocess.run(
            [str(binary), *command], cwd=destination, text=True, capture_output=True, check=True
        )
        return json.loads(result.stdout)

    expected = [json.loads(p.read_text()) for p in sorted((ROOT / "rules").glob("*/*/card.yaml"))]
    actual = invoke("list")
    assert exact(actual, sorted(expected, key=lambda card: card["id"]))
    for card in expected:
        assert exact(invoke("describe", "--rule", card["id"]), card)
    fixture = ROOT / "rules/apar/r25/vectors/fault"
    shutil.copyfile(fixture / "input.csv", destination / "input.csv")
    case = json.loads((fixture / "case.json").read_text())
    frozen = json.loads((fixture / "expected.json").read_text())
    (destination / "binding.json").write_text(json.dumps(case["aparBinding"]))
    (destination / "params.json").write_text(json.dumps(case["params"]))
    output = invoke(
        "apar",
        "--rule",
        "apar.r25",
        "--input",
        "input.csv",
        "--binding",
        "binding.json",
        "--params",
        "params.json",
    )
    assert isinstance(output, dict)
    for field, value in frozen.items():
        assert output_field(output[field], value, field)
    refused = subprocess.run(
        [str(binary), "apar", "--rule", "g36.fcu.fc01"],
        cwd=destination,
        capture_output=True,
        text=True,
        check=False,
    )
    assert refused.returncode != 0 and "not_implemented:" in refused.stderr
    receipt = {
        "catalogAndDescriptionsExact": len(expected),
        "aparFrozenCasesExact": 1,
        "unavailableBeforeInput": True,
        "runtimeCwd": str(destination),
        "binarySha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "scope": "Actual Rust1.85 cargo-installed CLI; explicit local extracted core patch, no registry publication. Developer conformance remains checkout-scoped.",
    }
    (destination / "actual.json").write_text(json.dumps(output))
    (destination / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
