"""Execute the guide's pure binding/rule/write-request example; never invoke history I/O."""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from packages.axon.harness.run import (  # noqa: E402
    ARTIFACTS,
    REPOSITORY,
    ROOT,
    execute_script,
    parse_output,
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", type=Path, default=REPOSITORY)
    parser.add_argument("--isolated-inputs", action="store_true")
    args = parser.parse_args()
    output = ARTIFACTS / "guide-example.json"
    output.unlink(missing_ok=True)
    script = (ROOT / "packages/axon/tests/guide-example.axon").read_text()
    records = parse_output(
        execute_script(
            script,
            "guide-example",
            library=True,
            repository=args.repository,
            isolated_inputs=args.isolated_inputs,
        )
    )
    output.write_text(json.dumps({"results": records}, indent=2) + "\n")
    print("Compiled pure guide example:", sum(row["pass"] for row in records), "/", len(records))
    for row in records:
        if not row["pass"]:
            print(row)
    return int(not records or any(not row["pass"] for row in records))


if __name__ == "__main__":
    raise SystemExit(main())
