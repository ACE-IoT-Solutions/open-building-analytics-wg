"""Prove frozen scientific source equivalence under namespace/path adaptation only."""

import argparse
import hashlib
import json
import re
from pathlib import Path
import subprocess
import tempfile


def digest(body):
    return hashlib.sha256(body).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("adopted", type=Path)
    parser.add_argument("--rustfmt", default="rustfmt")
    args = parser.parse_args()
    records = []
    for source in sorted((args.candidate / "src").rglob("*.rs")):
        if source.name == "main.rs":
            continue
        target = args.adopted / source.relative_to(args.candidate / "src")
        transformed = source.read_text().replace("crate::", "crate::schedule_runtime::")
        transformed = transformed.replace("../data/", "data/")
        with tempfile.TemporaryDirectory() as directory:
            temporary = Path(directory) / "source.rs"
            temporary.write_text(transformed)
            subprocess.run(
                [
                    args.rustfmt,
                    "--edition",
                    "2021",
                    "--config",
                    "skip_children=true",
                    str(temporary),
                ],
                check=True,
            )
            expected = temporary.read_bytes()
        actual = target.read_bytes()
        assert actual == expected, target
        records.append(
            {
                "source": str(source.relative_to(args.candidate)),
                "sourceSha256": digest(source.read_bytes()),
                "adoptedSha256": digest(actual),
            }
        )
    main_source = (args.candidate / "src/main.rs").read_text()
    extracted = {
        "transport.rs": re.sub(
            r"\bValue\b",
            "serde_json::Value",
            main_source[main_source.index("fn decode") : main_source.index("fn run")],
        ).replace("fn decode", "pub(super) fn decode"),
        "frozen_tests.rs": "use super::*;\n" + main_source[main_source.index("#[cfg(test)]") :],
    }
    for filename, text in extracted.items():
        with tempfile.TemporaryDirectory() as directory:
            temporary = Path(directory) / filename
            temporary.write_text(text)
            subprocess.run(
                [
                    args.rustfmt,
                    "--edition",
                    "2021",
                    "--config",
                    "skip_children=true",
                    str(temporary),
                ],
                check=True,
            )
            expected = temporary.read_bytes()
        target = args.adopted / filename
        assert target.read_bytes() == expected, target
        records.append({"source": "src/main.rs:" + filename, "adoptedSha256": digest(expected)})
    for source in sorted((args.candidate / "data").iterdir()):
        target = (
            Path(__file__).parent / "source-policies" / source.name
            if source.name in {"message-policy-v2.json", "number-token-policy-v3.md"}
            else args.adopted / "data" / source.name
        )
        assert source.read_bytes() == target.read_bytes()
        records.append({"source": "data/" + source.name, "sha256": digest(source.read_bytes())})
    for name in ["LICENSE", "POSTGRESQL-COPYRIGHT", "OPENFDD-LICENSE"]:
        source = args.candidate / name
        assert source.read_bytes() == (args.adopted / "licenses" / name).read_bytes()
        records.append({"source": name, "sha256": digest(source.read_bytes())})
    print(
        json.dumps(
            {
                "candidateCommit": "c932148f87e5a95238b150687380549461c01eea",
                "scientificChanges": 0,
                "files": records,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
