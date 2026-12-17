"""Prepare pinned browser cases and observed native bytes; never generate expectations."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from conformance.profile_runner import compact_json, strict_response  # noqa: E402
from conformance.unitary_szvav import cases, compare  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rust-cli", type=Path, required=True)
    parser.add_argument("--playwright", action="store_true")
    args = parser.parse_args()
    binary = args.rust_cli.resolve()
    output = Path(tempfile.mkdtemp(prefix="oba-szvav-browser-inputs-"))
    inputs = list(cases(ROOT))
    if len(inputs) != 253:
        raise ValueError("Require all 253 original source-pinned SZVAV cases")
    before = {
        "binary": str(binary),
        "binarySha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "cases": len(inputs),
        "observerSha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "scope": "Independent original expectations; observed native bytes are regression baseline",
    }
    (output / "before.json").write_text(json.dumps(before, indent=2) + "\n")
    answers = []
    for index, case in enumerate(inputs):
        execution = subprocess.run(
            [str(binary), "unitary-szvav", "--rule", case["ruleId"]],
            input=compact_json(case["request"]) + "\n",
            text=True,
            capture_output=True,
            cwd=output,
        )
        (output / f"{index:03d}-stdout.txt").write_text(execution.stdout)
        (output / f"{index:03d}-stderr.txt").write_text(execution.stderr)
        if execution.returncode or len(execution.stdout.splitlines()) != 1:
            raise ValueError(f"Native baseline refused {case['id']}; evidence: {output}")
        actual = strict_response(execution.stdout)
        if compare(actual, case["expected"]):
            raise ValueError(f"Native baseline differs for {case['id']}; evidence: {output}")
        answers.append({**case, "nativeRaw": execution.stdout.rstrip("\r\n")})
    if hashlib.sha256(binary.read_bytes()).hexdigest() != before["binarySha256"]:
        raise ValueError("Native baseline executable changed during capture")
    result = output / "inputs253.json"
    result.write_text(json.dumps(answers, ensure_ascii=True, allow_nan=False) + "\n")
    if args.playwright:
        from scripts.szvav_package.browser_support import prepare

        environment = os.environ.copy()
        environment.update(prepare(output))
        environment["SZVAV_INPUTS"] = str(result)
        (output / "playwright-environment.json").write_text(
            json.dumps(
                {
                    key: value
                    for key, value in environment.items()
                    if key.startswith(("SZVAV_", "OA_BROWSER_"))
                },
                indent=2,
            )
            + "\n"
        )
        print(f"Browser fixtures: {output}", file=sys.stderr, flush=True)
        raise SystemExit(
            subprocess.run(
                ["npx", "playwright", "test", "--workers=1"], cwd=ROOT / "web", env=environment
            ).returncode
        )
    print(result)


if __name__ == "__main__":
    main()
