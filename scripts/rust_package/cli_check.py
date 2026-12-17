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


def jsonl_line(raw: str) -> str:
    """Replace formatting line breaks only; retain numeric tokens and token boundaries."""
    quoted = escaped = False
    result: list[str] = []
    for character in raw:
        if quoted:
            if character in "\r\n":
                raise ValueError("Literal line break in a string cannot be a JSONL record")
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                quoted = False
        elif character == '"':
            quoted = True
        elif character in "\r\n":
            character = " "
        result.append(character)
    return "".join(result)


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
    # Explicit external fixtures contain data only; the installed runtime retains its
    # compiled catalog, availability guard and native kernels.
    fixtures = destination / "fixtures"
    shutil.copytree(ROOT / "spec", fixtures / "spec")
    # Literal hand inputs/expectations are external data, never checkout runtime code.
    for name in ("vpacc-rich-hand-contracts", "vpacc-rich-supplement"):
        source = ROOT / "docs/evidence" / name / "_generated"
        for path in source.rglob("*.json"):
            target = fixtures / path.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
    from conformance.schedule_runtime import copy_context

    copy_context(ROOT, fixtures)
    expected_cases = 0
    for card_path in sorted((ROOT / "rules").glob("*/*/card.yaml")):
        card = json.loads(card_path.read_text())
        target = fixtures / card_path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(card_path, target)
        vectors = card_path.with_name("vectors")
        if vectors.is_dir():
            vector_target = target.with_name("vectors")
            if vector_target.exists():
                if vector_target.is_symlink():
                    raise ValueError("Symlinked pre-copied CLI fixture directory")
                for existing in vector_target.rglob("*"):
                    if existing.is_symlink():
                        raise ValueError("Symlinked pre-copied CLI fixture")
                    if existing.is_file():
                        original = vectors / existing.relative_to(vector_target)
                        if not original.is_file() or (
                            existing.read_bytes() != original.read_bytes()
                        ):
                            raise ValueError("Conflicting pre-copied CLI fixture")
            shutil.copytree(vectors, vector_target, dirs_exist_ok=True)
        if card["implementations"]["rust"]["status"] in {"implemented", "verified"}:
            filename = "request.json" if "scheduleRuntime" in card["pipeline"] else "case.json"
            expected_cases += len(list(vectors.glob("*/" + filename)))
    completed = subprocess.run(
        [
            str(binary),
            "conformance",
            "--fixture-root",
            str(fixtures),
            "--rules",
            "*",
            "--out",
            str(destination / "all-native-results.json"),
        ],
        cwd=destination,
        capture_output=True,
        text=True,
        check=False,
    )
    (destination / "all-native.stdout").write_text(completed.stdout)
    (destination / "all-native.stderr").write_text(completed.stderr)
    assert completed.returncode == 0
    all_cases = json.loads((destination / "all-native-results.json").read_text())["results"]
    assert len(all_cases) == expected_cases and all(row["pass"] for row in all_cases)
    from conformance.reset_trim import compare as compare_reset_trim
    from conformance.reset_trim import decode_case, request_json

    reset_trim_cases = 0
    for card in expected:
        if "resetTrim" not in card["pipeline"] or card["implementations"]["rust"]["status"] not in {
            "implemented",
            "verified",
        }:
            continue
        slug = card["id"].removeprefix("openfdd.")
        for path in sorted((fixtures / "rules/openfdd" / slug).glob("vectors/*/case.json")):
            literal = decode_case(path, card["id"], root=fixtures)
            request_path = destination / "reset-trim-request.json"
            request_path.write_text(request_json(path, card["id"], root=fixtures))
            execution = subprocess.run(
                [str(binary), "reset-trim", "--rule", card["id"], "--request", str(request_path)],
                cwd=destination,
                capture_output=True,
                text=True,
                check=False,
            )
            observed = json.loads(
                execution.stdout if execution.returncode == 0 else execution.stderr
            )
            assert not compare_reset_trim(observed, literal["expected"]), literal["case_id"]
            reset_trim_cases += 1
    from conformance.schedule_runtime import compare as compare_schedule
    from conformance.schedule_runtime import decode_case as decode_schedule

    schedule_cases = 0
    for card in expected:
        if "scheduleRuntime" not in card["pipeline"] or card["implementations"]["rust"][
            "status"
        ] not in {"implemented", "verified"}:
            continue
        folder = fixtures / "rules/openfdd" / card["id"].removeprefix("openfdd.")
        cases = [
            decode_schedule(path, card["id"], root=fixtures)
            for path in sorted(folder.glob("vectors/*/request.json"))
        ]
        assert cases, card["id"]
        request_path = destination / (card["id"] + "-requests.jsonl")
        request_path.write_text("\n".join(jsonl_line(case["request"]) for case in cases) + "\n")
        execution = subprocess.run(
            [str(binary), "schedule-runtime", "--rule", card["id"], "--request", str(request_path)],
            cwd=destination,
            capture_output=True,
            text=True,
            check=False,
        )
        (destination / (card["id"] + "-cli.stdout")).write_text(execution.stdout)
        (destination / (card["id"] + "-cli.stderr")).write_text(execution.stderr)
        assert execution.returncode == int(any("error" in case["expected"] for case in cases))
        lines = execution.stdout.splitlines()
        assert len(lines) == len(cases)
        for line, case in zip(lines, cases, strict=True):
            assert not compare_schedule(json.loads(line), case["expected"]), case["case_id"]
        schedule_cases += len(cases)
    receipt = {
        "scheduleRuntimeDirectJsonlSourceCases": schedule_cases,
        "scheduleJsonlProjection": "Only CR/LF outside strings replaced with spaces; all numeric tokens, duplicate keys and token boundaries retained",
        "resetTrimExactLiteralCases": reset_trim_cases,
        "catalogAndDescriptionsExact": len(expected),
        "aparFrozenCasesExact": 1,
        "unavailableBeforeInput": True,
        "allExternalFixtureNativeCases": len(all_cases),
        "economizerNativeCases": sum(
            row["ruleId"].startswith("openfdd.econ-") for row in all_cases
        ),
        "runtimeCwd": str(destination),
        "binarySha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "scope": "Actual Rust1.85 cargo-installed CLI; local extracted core patch, no publication. Explicit external fixtures are data only; no checkout kernels/cards read by installed runtime.",
    }
    (destination / "actual.json").write_text(json.dumps(output))
    (destination / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
