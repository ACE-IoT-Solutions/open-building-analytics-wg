"""Literal fixture transport and documented historical-name projection only."""

from copy import deepcopy
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
INTAKE = ROOT / "docs/evidence/apar-intake"


def document(name):
    return json.loads((INTAKE / name).read_text())


def expand(values):
    result = []
    for value in values:
        if isinstance(value, dict) and set(value) == {"value", "count"}:
            result.extend([value["value"]] * value["count"])
        else:
            result.append(value)
    return result


def base(number):
    path = ROOT / f"rules/apar/r{number:02}/vectors/fault/case.json"
    case = json.loads(path.read_text())
    card = json.loads((path.parents[2] / "card.yaml").read_text())
    return card, deepcopy(case["aparBinding"]), case["params"].copy()


def frame(times, occupied, modes, **columns):
    return pd.DataFrame(
        {"ahu_occupied_operation_status": occupied, "apar_operating_mode": modes, **columns},
        index=times,
        dtype=object,
    )
