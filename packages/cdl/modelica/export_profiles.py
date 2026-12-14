"""Emit Modelica for declared default graphs; external roundtrip limits remain explicit."""

import json
from pathlib import Path
import subprocess

PACKAGE = Path(__file__).resolve().parents[1]
ROOT = PACKAGE.parents[1]


def main():
    output = PACKAGE / "modelica/generated"
    output.mkdir(exist_ok=True)
    records = []
    for path in sorted((ROOT / "rules").glob("*/*/card.yaml")):
        card = json.loads(path.read_text())
        entry = card["implementations"]["cdl"]
        if entry["status"] == "not_implemented":
            continue
        source = ROOT / entry["path"]
        target = output / (card["id"] + ".mo")
        subprocess.run(
            [
                "cargo",
                "run",
                "--manifest-path",
                str(PACKAGE / "Cargo.toml"),
                "--locked",
                "--bin",
                "oba-modelica",
                "--",
                str(source),
                str(target),
            ],
            check=True,
        )
        records.append(
            {
                "ruleId": card["id"],
                "source": str(source.relative_to(ROOT)),
                "output": str(target.relative_to(ROOT)),
            }
        )
    if not records:
        raise SystemExit("No declared default CDL graphs to export")
    (PACKAGE / "build/modelica-emission.json").write_text(
        json.dumps(
            {
                "scope": "Emission only; no numerical Modelica parity or full constraint roundtrip",
                "models": records,
            },
            indent=2,
        )
        + "\n"
    )
    print(f"Emitted {len(records)} Modelica default profiles; roundtrip gaps remain separate")


if __name__ == "__main__":
    main()
