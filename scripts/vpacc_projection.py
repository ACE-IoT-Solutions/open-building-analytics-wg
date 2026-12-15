"""Verify literal/RLE custody only; never evaluate a process error or CUSUM."""

from copy import deepcopy
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json


def read(path):
    return json.loads(path.read_text())


def timestamps(given):
    if "timestamps" in given:
        return given["timestamps"]
    return [
        tick
        for tick in range(given["start"], given["through"] + 1, given["stepSeconds"])
        if tick not in given.get("omit", [])
    ]


def expanded_expected(source, ticks, policy):
    if "expectedAdmission" in source:
        return {"policyId": policy, "error": {"code": source["expectedAdmission"]["reason"]}}
    frozen = source.get("expected", source.get("expectedRle"))
    arrays = {}
    for field in ("raw", "confirmed", "S", "T"):
        if "allRaw" in frozen:
            arrays[field] = [frozen["all" + field[0].upper() + field[1:]]] * len(ticks)
        elif "tail" in frozen:
            tail = dict(zip(frozen["tailTimestamps"], frozen["tail"][field], strict=True))
            arrays[field] = [tail.get(tick, frozen["before3600"][field]) for tick in ticks]
        else:
            arrays[field] = frozen[field]
    return {
        "policyId": policy,
        "raw": arrays["raw"],
        "confirmed": arrays["confirmed"],
        "summary": frozen["summary"],
        "diagnostics": {"upperCusum": arrays["S"], "lowerCusum": arrays["T"]},
    }


def validate_projection(root):
    base = root / "docs/evidence/c5-metadata-admission"
    entries = read(base / "fixture-projection.json")["cases"]
    identities, errors = set(), []
    for entry in entries:
        source_path = base / "frozen-candidates" / entry["source"]
        if hashlib.sha256(source_path.read_bytes()).hexdigest() != entry["sourceSha256"]:
            errors.append("Frozen condition witness changed")
        source = read(source_path)
        target = root / entry["target"]
        case, expected = read(target / "case.json"), read(target / "expected.json")
        identity = (case["vpaccBinding"]["channel"], case["id"])
        if identity in identities:
            errors.append(f"Duplicate condition identity {identity}")
        identities.add(identity)
        given = source.get("input", source.get("inputRle"))
        ticks = timestamps(given)
        binding = case["vpaccBinding"]
        if expected != expanded_expected(source, ticks, binding["policyId"]):
            errors.append(f"{identity}: copied literal expectation differs")
        calibration = deepcopy(read(source_path.parents[2] / "calibration.json"))
        calibration.update(source.get("calibrationPatch", {}))
        if binding["calibration"] != calibration:
            errors.append(f"{identity}: explicit hand calibration differs")
        with (target / "input.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        if len(rows) != len(ticks):
            errors.append(f"{identity}: input row membership differs")
            continue
        for tick, row in zip(ticks, rows, strict=True):
            values = {**given.get("constants", {}), **given.get("overrides", {}).get(str(tick), {})}
            clock = (
                (datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=tick))
                .isoformat()
                .replace("+00:00", "Z")
            )
            projected = {"timestamp_utc": clock, "equipment_id": binding["hardwareId"]}
            for name, role in binding["roles"].items():
                value = values.get(name)
                projected[role["column"]] = (
                    ""
                    if value is None
                    else str(value).lower()
                    if isinstance(value, bool)
                    else str(value)
                )
            if row != projected:
                errors.append(f"{identity}: copied input differs at {tick}")
    if len(identities) != 72:
        errors.append("Expected exactly 72 unique frozen condition controls")
    return errors
