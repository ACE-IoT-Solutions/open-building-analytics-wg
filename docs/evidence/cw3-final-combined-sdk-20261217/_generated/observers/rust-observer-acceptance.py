"""Exercise the packaged core in an external consumer using frozen public fixtures."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path
from typing import Any

ROOT = Path('/tmp/oba-cw3-final-combined-sdk-20261217/source')


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(destination: Path) -> dict[tuple[str, str], dict]:
    expected = {}
    requests: list[dict[str, Any] | str] = [{"metadata": True}]
    cards = []
    for path in sorted((ROOT / "rules").glob("*/*/card.yaml")):
        card = json.loads(path.read_text())
        cards.append(card)
        if card["implementations"]["rust"]["status"] not in ("implemented", "verified"):
            continue
        for folder in sorted((path.parent / "vectors").iterdir()):
            if "scheduleRuntime" in card["pipeline"]:
                from conformance.schedule_runtime import decode_case

                literal = decode_case(folder / "request.json", card["id"], root=ROOT)
                key = (card["id"], literal["id"])
                assert key not in expected
                expected[key] = literal["expected"]
                header = json.dumps({"ruleId": card["id"], "caseId": literal["id"]})
                # Encode the request as a string to preserve even deliberately invalid JSON.
                requests.append(
                    header[:-1]
                    + ',"scheduleRuntimeRequest":'
                    + json.dumps(literal["request"])
                    + "}"
                )
                continue
            case = json.loads((folder / "case.json").read_text())
            if "resetTrim" in card["pipeline"]:
                from conformance.reset_trim import decode_case, request_json

                literal = decode_case(folder / "case.json", card["id"], root=ROOT)
                key = (card["id"], literal["case_id"])
                assert key not in expected
                expected[key] = literal["expected"]
                header = json.dumps({"ruleId": card["id"], "caseId": literal["case_id"]})
                # JSONL removes only structural CR/LF. Escaped string content,
                # source object insertion order and numeric lexemes stay intact.
                raw = request_json(folder / "case.json", card["id"], root=ROOT)
                raw = raw.replace("\r", "").replace("\n", "")
                requests.append(header[:-1] + ',"resetTrimRequest":' + raw + "}")
                continue
            result = json.loads((folder / "expected.json").read_text())
            key = (card["id"], case["id"])
            assert key not in expected
            if "vpacc" in card["pipeline"]:
                from conformance.vpacc import decode_case, rich_expected

                expected[key] = rich_expected(ROOT, folder / "case.json")
                requests.append(
                    {
                        "ruleId": card["id"],
                        "caseId": case["id"],
                        "vpaccRequest": decode_case(folder / "case.json"),
                    }
                )
                continue
            if "economizerScreening" in card["pipeline"]:
                from conformance.economizer import decode_case

                expected[key] = result
                requests.append(
                    {
                        "ruleId": card["id"],
                        "caseId": case["id"],
                        "economizerRequest": decode_case(folder / "case.json", card["id"]),
                    }
                )
                continue
            if "aircx" in card["pipeline"]:
                from conformance.aircx import decode_case, decode_expected

                table = decode_case(case)
                expected[key] = decode_expected(result, table)
                requests.append(
                    {
                        "ruleId": card["id"],
                        "caseId": case["id"],
                        "aircxRequest": {
                            "frame": table,
                            "parameters": case["parameters"],
                            "aircx_binding": case["binding"],
                        },
                    }
                )
                continue
            with (folder / "input.csv").open(newline="") as stream:
                reader = csv.DictReader(stream)
                headers = reader.fieldnames
                assert headers is not None
                rows = list(reader)
            columns = {}
            for name in headers:
                if name == "timestamp_utc":
                    continue
                values = []
                for row in rows:
                    if name == "equipment_id":
                        values.append(row[name])
                    else:
                        token = row[name].strip()
                        decimal = re.fullmatch(
                            r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", token
                        )
                        value = float(token) if decimal else None
                        values.append(value if value is None or math.isfinite(value) else None)
                columns[name] = values
            key = (card["id"], case["id"])
            assert key not in expected
            expected[key] = result
            parameters = dict(case["params"])
            if (
                card["pipeline"].get("profile") or card["pipeline"].get("sourceScreening")
            ) and case.get("pollSeconds") is not None:
                parameters["pollSeconds"] = case["pollSeconds"]
            requests.append(
                {
                    "ruleId": card["id"],
                    "caseId": case["id"],
                    "params": parameters,
                    "timestampsUtc": [row["timestamp_utc"] for row in rows],
                    "columns": columns,
                    "aparBinding": case.get("aparBinding"),
                    "screeningBinding": case.get("screeningBinding"),
                }
            )
    (destination / "requests.jsonl").write_text(
        "".join(
            (
                row
                if isinstance(row, str)
                else json.dumps(row, separators=(",", ":"), allow_nan=False)
            )
            + "\n"
            for row in requests
        )
    )
    (destination / "expected.json").write_text(json.dumps(cards))
    (destination / "frozen-results.json").write_text(
        json.dumps([{"ruleId": k[0], "caseId": k[1], "expected": v} for k, v in expected.items()])
    )
    return expected


def main() -> None:
    sys.path.insert(0, str(ROOT))
    from scripts.rust_package.compare import exact, output_field

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--toolchain", default="1.85.0")
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    destination = args.out.resolve()
    destination.mkdir(parents=True, exist_ok=False)
    archive = args.archive or ROOT / "target/package/oba-rules-0.1.0.crate"
    if archive.stat().st_size > 10 * 1024 * 1024:
        raise ValueError("Crate archive exceeds the 10 MiB registry budget")
    shutil.copyfile(archive, destination / archive.name)
    with tarfile.open(destination / archive.name) as package:
        package.extractall(destination, filter="data")
    consumer = destination / "consumer"
    (consumer / "src").mkdir(parents=True)
    shutil.copyfile(Path(__file__).with_name("consumer.rs"), consumer / "src/main.rs")
    (consumer / "Cargo.toml").write_text(
        '[package]\nname="oba-external-acceptance"\nversion="0.0.0"\nedition="2021"\n'
        'rust-version="1.85"\npublish=false\n[workspace]\n[dependencies]\n'
        'oba-rules={version="=0.1.0",path="../oba-rules-0.1.0"}\n'
        'serde_json={version="=1.0.145",features=["float_roundtrip","arbitrary_precision","raw_value"]}\n'
        'chrono="0.4"\n'
    )
    expected = prepare(destination)
    command = ["rustup", "run", args.toolchain, "cargo"]
    environment = os.environ.copy()
    environment.pop("CARGO_TARGET_DIR", None)
    for tool in ("rustc", "rustdoc"):
        environment[tool.upper()] = subprocess.check_output(
            ["rustup", "which", "--toolchain", args.toolchain, tool], text=True
        ).strip()
    environment["PATH"] = str(Path(environment["RUSTC"]).parent) + os.pathsep + environment["PATH"]
    with (destination / "packaged-tests.log").open("w") as log:
        subprocess.run(
            command + ["test", "--offline", "--locked"],
            cwd=destination / "oba-rules-0.1.0",
            stdout=log,
            stderr=log,
            check=True,
            env=environment,
        )
    with (destination / "build.log").open("w") as log:
        subprocess.run(
            command + ["build", "--offline"],
            cwd=consumer,
            stdout=log,
            stderr=log,
            check=True,
            env=environment,
        )
    used = destination / "used-consumer-before-science"
    shutil.copy2(consumer / "target/debug/oba-external-acceptance", used)
    (destination / "used-consumer-before-science.json").write_text(json.dumps({"path":str(used),"sha256":digest(used)},indent=2)+"\n")
    with (
        (destination / "requests.jsonl").open() as source,
        (destination / "actual.jsonl").open("w") as target,
    ):
        subprocess.run(
            [str(consumer / "target/debug/oba-external-acceptance")],
            cwd=destination,
            stdin=source,
            stdout=target,
            check=True,
        )
    actual = [json.loads(line) for line in (destination / "actual.jsonl").read_text().splitlines()]
    assert exact(actual[0], json.loads((destination / "expected.json").read_text()))
    assert len(actual) == len(expected) + 1
    seen = set()
    for row in actual[1:]:
        key = (row["ruleId"], row["caseId"])
        assert key not in seen
        seen.add(key)
        if key[0] in {"openfdd.reset-1", "openfdd.trim-1"}:
            from conformance.reset_trim import compare as compare_reset_trim

            assert not compare_reset_trim(row["output"], expected[key]), key
        elif key[0].startswith("vpacc."):
            from conformance.vpacc import compare as compare_vpacc

            assert not compare_vpacc(row["output"], expected[key]), key
        elif key[0].startswith("openfdd.econ-"):
            from conformance.economizer import compare as compare_economizer

            assert not compare_economizer(row["output"], expected[key]), key
        elif key[0].startswith("aircx."):
            from conformance.aircx import compare as compare_completed

            assert not compare_completed(row["output"], expected[key]), key
        else:
            for field, value in expected[key].items():
                assert output_field(row["output"][field], value, field), (key, field)
    assert seen == expected.keys()
    with (destination / "guards.json").open("w") as target:
        subprocess.run(
            [str(consumer / "target/debug/oba-external-acceptance")],
            cwd=destination,
            input='{ "guards": true }\n',
            text=True,
            stdout=target,
            check=True,
        )
    bundled_registry = destination / "oba-rules-0.1.0/bundle/spec/apar/registry.json"
    original = bundled_registry.read_bytes()
    tamper_checks = []
    for name in ("changed", "missing"):
        if name == "changed":
            bundled_registry.write_bytes(original + b" ")
        else:
            bundled_registry.unlink()
        with (destination / f"tamper-{name}.log").open("w") as log:
            result = subprocess.run(
                command + ["build", "--offline"],
                cwd=consumer,
                stdout=log,
                stderr=log,
                check=False,
                env=environment,
            )
        assert result.returncode != 0
        text = (destination / f"tamper-{name}.log").read_text()
        assert "checksum mismatch" in text if name == "changed" else "bundled metadata file" in text
        bundled_registry.write_bytes(original)
        tamper_checks.append(name)
    with (destination / "restored-build.log").open("w") as log:
        subprocess.run(
            command + ["build", "--offline", "--locked"],
            cwd=consumer,
            stdout=log,
            stderr=log,
            check=True,
            env=environment,
        )
    receipt = {
        "actualArtifactTamperRefusals": tamper_checks,
        "packagedCargoTestPassed": True,
        "externalTypedGuards": json.loads((destination / "guards.json").read_text()),
        "scope": "Extracted crate and external consumer; no checkout reads at build/runtime",
        "toolchain": args.toolchain,
        "nativeCases": len(expected),
        "preparedAPARFullOutputParityCases": sum(key[0].startswith("apar.") for key in seen),
        "exactExpectedFields": True,
        "completedWindowTenFieldCases": sum(key[0].startswith("aircx.") for key in seen),
        "economizerExactSourceFiveOrTypedErrorCases": sum(
            key[0].startswith("openfdd.econ-") for key in seen
        ),
        "resetTrimExactLiteralCases": sum(
            key[0] in {"openfdd.reset-1", "openfdd.trim-1"} for key in seen
        ),
        "catalogCards": len(actual[0]),
        "catalogAllParsedObjectsExact": True,
        "crateSha256": digest(archive),
        "inputSha256": digest(destination / "requests.jsonl"),
        "actualSha256": digest(destination / "actual.jsonl"),
        "consumerSourceSha256": digest(consumer / "src/main.rs"),
    }
    (destination / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
