"""Verify literal/RLE custody only; never evaluate a process error or CUSUM."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import hashlib
import json

from scripts.vpacc_fixture import load_fixture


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
    additions = root / "docs/evidence/vpacc-native-contract-corrections/fixture-projection.json"
    entries = [{**entry, "sourceRoot": base / "frozen-candidates"} for entry in entries]
    if additions.exists():
        entries += [{**entry, "sourceRoot": root} for entry in read(additions)["cases"]]
    identities, errors = set(), []
    for entry in entries:
        source_path = entry["sourceRoot"] / entry["source"]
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
        calibration_path = (
            root / entry["calibration"]
            if "calibration" in entry
            else source_path.parents[2] / "calibration.json"
        )
        calibration = deepcopy(read(calibration_path))
        calibration.update(source.get("calibrationPatch", {}))
        if binding["calibration"] != calibration:
            errors.append(f"{identity}: explicit hand calibration differs")
        try:
            _, rows = load_fixture(target / "case.json")
        except ValueError as failure:
            errors.append(f"{identity}: malformed explicit input: {failure}")
            continue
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
                    value
                    if "typedInput" in case
                    else (
                        ""
                        if value is None
                        else str(value).lower()
                        if isinstance(value, bool)
                        else str(value)
                    )
                )
            type_changed = "typedInput" in case and any(
                type(row.get(key)) is not type(value) for key, value in projected.items()
            )
            if row != projected or type_changed:
                errors.append(f"{identity}: copied input differs at {tick}")
    if len(identities) != len(entries):
        errors.append("Expected one unique condition for each pinned hand witness")
    return errors
