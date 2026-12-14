"""CSV/Zinc serialization and independent literal comparisons; no evaluator math."""

import csv
import json
import math
from pathlib import Path
import re
from typing import Any

from packages.axon.harness.run import RULES, input_rows, parameters, unit_name

DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def zinc_number(value: Any, unit: str) -> str:
    if isinstance(value, str) and not DECIMAL.fullmatch(value.strip()):
        return "N"
    if isinstance(value, bool) or value is None:
        return "N"
    try:
        scalar = float(value)
    except (TypeError, ValueError, OverflowError):
        return "N"
    return repr(scalar) + unit if math.isfinite(scalar) else "N"


def jobs(repository: Path):
    records: list[dict[str, Any]] = []
    expectations = {}
    for rule_id, (folder, _) in RULES.items():
        directory = repository / "rules" / folder
        card = json.loads((directory / "card.yaml").read_text())
        roles = card["roles"]["required"]
        for path in sorted((directory / "vectors").glob("*/case.json")):
            case = json.loads(path.read_text())
            input_rows(path.parent / "input.csv", card)  # Existing strict clock/shape validation.
            parameters(card, case.get("params", {}))
            with (path.parent / "input.csv").open() as stream:
                rows = list(csv.DictReader(stream))
            zinc = ['ver:"3.0"', ",".join(["ts", *[r["name"] for r in roles]])]
            for row in rows:
                zinc.append(
                    ",".join(
                        [row["timestamp_utc"].replace("+00:00", "Z")]
                        + [zinc_number(row[r["name"]], unit_name(r["unit"])) for r in roles]
                    )
                )
            override = (
                "{"
                + " ".join(
                    p["name"]
                    + ":"
                    + zinc_number(
                        case.get("params", {}).get(p["name"], p["default"]), unit_name(p["unit"])
                    )
                    for p in card["parameters"]
                )
                + "}"
            )
            identity = rule_id + "/" + case["id"]
            if identity in expectations:
                raise ValueError("Duplicate canonical case ID")
            expectations[identity] = (
                card,
                case,
                json.loads((path.parent / "expected.json").read_text()),
            )
            records.append(
                {
                    "id": identity,
                    "ruleId": rule_id,
                    "historyZinc": "\n".join(zinc) + "\n",
                    "overridesZinc": override,
                }
            )
    return records, expectations
