"""Fixed physical availability and source custody before caller payload or connection."""

import hashlib
import json
from pathlib import Path

from .errors import PROFILE, Refusal

BASE = Path(__file__).parent
IDS = frozenset(
    "aircx." + name
    for name in (
        "air.low-sat",
        "air.high-sat",
        "air.no-sat-target-reset",
        "air.unoccupied-fan-operation",
        "air.low-duct-pressure",
        "air.high-duct-pressure",
        "air.no-pressure-target-reset",
        "econ.temperature-sensor-inconsistency",
        "econ.insufficient-economizing",
        "econ.unnecessary-economizing",
        "econ.excess-outdoor-intake",
        "econ.insufficient-outdoor-intake",
        "hw.high-loop-pressure",
        "hw.no-loop-pressure-target-reset",
        "hw.high-supply-water-temperature",
        "hw.no-supply-water-target-reset",
        "hw.low-water-delta-t",
    )
)


def data(relative):
    path = BASE / "_data" / relative
    return json.loads(path.read_bytes())


def group(condition_id):
    part = condition_id.split(".")[1]
    return {"air": "airside", "econ": "economizer", "hw": "hot-water"}[part]


def verify():
    try:
        value = json.loads((BASE / "artifact_lock.json").read_bytes())
        if type(value) is not dict or set(value) != {"files"} or type(value["files"]) is not dict:
            raise ValueError("Artifact map required")
        actual = {}
        for path in BASE.rglob("*"):
            if path.is_file() and path.suffix == ".pyc" and path.parent.name == "__pycache__":
                continue
            if path.is_symlink():
                raise ValueError("Source cannot borrow a symlink")
            if path.is_file() and path not in (
                BASE / "artifact_lock.json",
                BASE / "_artifact.json",
            ):
                actual[path.relative_to(BASE).as_posix()] = hashlib.sha256(
                    path.read_bytes()
                ).hexdigest()
        if value["files"] != actual:
            raise ValueError("Installed source/data/card closure changed")
    except (OSError, ValueError, TypeError) as error:
        raise Refusal("invalid_configuration", "/card/source") from error


def preflight(condition_id, backend):
    if type(condition_id) is not str or condition_id not in IDS:
        raise Refusal("unknown_rule", "/conditionId")
    try:
        card = json.loads((BASE / "cards" / (condition_id + ".json")).read_bytes())
        if type(card) is not dict or type(card.get("implementations")) is not dict:
            raise ValueError("Physical card object required")
        cap = card["implementations"].get("sql")
        if type(cap) is not dict:
            raise ValueError("Physical SQL capability required")
        if type(cap.get("status")) is not str or cap["status"] not in ("implemented", "verified"):
            raise NotImplementedError("not_implemented: no native SQL kernel for " + condition_id)
        if (
            card.get("id") != condition_id
            or card.get("pipeline")
            != {
                "aircx": {
                    "conditionId": condition_id,
                    "groupId": group(condition_id),
                    "policyId": PROFILE,
                }
            }
            or cap.get("path") != "packages/sql/aircx/rules/" + condition_id[6:] + ".sql"
            or cap.get("expressible") is not True
        ):
            raise ValueError("Physical selected pipeline/path differs")
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise Refusal("invalid_configuration", "/card") from error
    if type(backend) is not str or backend not in ("postgres", "duckdb"):
        raise Refusal("invalid_configuration", "/backend")
    verify()
    return data("spec/aircx/conditions/" + condition_id + ".json")
