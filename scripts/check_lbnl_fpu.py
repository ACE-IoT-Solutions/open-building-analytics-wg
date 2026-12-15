"""Check the attributed observation crop and SI transport, without a VPACC assessment."""

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MEMBER_SHA = "180a7c2ad9b62b77fe0aa9989d5a3fb36bb7abb474019f765a0e27fdee15c0fa"


def validate(root: Path = ROOT) -> int:
    folder = root / "web/public/datasets/lbnl-fpu"
    manifest = json.loads((folder / "manifest.json").read_text())
    source = manifest["source"]
    if source["memberSha256"] != MEMBER_SHA or source["memberCrc32"] != "e7e60201":
        raise ValueError("FPU member identity differs from the actual acquisition witness")
    if source["archiveWholeSha256"] is not None or source["archiveWholeHashClaim"]:
        raise ValueError("Selected-range acquisition cannot claim a whole-archive hash")
    for name, expected in manifest["files"].items():
        data = (folder / name).read_bytes()
        if len(data) != expected["bytes"] or hashlib.sha256(data).hexdigest() != expected["sha256"]:
            raise ValueError(f"FPU crop drift: {name}")
    reproducer = manifest["reproducer"]
    if hashlib.sha256((root / reproducer["path"]).read_bytes()).hexdigest() != reproducer["sha256"]:
        raise ValueError("FPU reproducer changed; rerun exact-member reproduction")
    with (folder / "raw.csv").open() as stream:
        raw = list(csv.DictReader(stream))
    with (folder / "observations.csv").open() as stream:
        si_csv = list(csv.DictReader(stream))
    observations = json.loads((folder / "observations.json").read_text())
    if len(raw) != 240 or len(si_csv) != 240 or len(observations) != 240:
        raise ValueError("FPU observation membership is incomplete")
    for index, (original, si, encoded) in enumerate(zip(raw, si_csv, observations, strict=True)):
        if (
            original["Datetime"] != encoded["source_timestamp_unqualified"]
            or si["source_timestamp_unqualified"] != original["Datetime"]
        ):
            raise ValueError("FPU raw clock token was changed")
        expected = {
            "elapsed_seconds": index * 60,
            "zone_temperature_C": (float(original["RM_TEMP_W"]) - 32) * 5 / 9,
            "zone_heating_target_C": (float(original["RMHTGSPT_W"]) - 32) * 5 / 9,
            "zone_cooling_target_C": (float(original["RMCLGSPT_W"]) - 32) * 5 / 9,
            "primary_airflow_m3_s": float(original["VAV_PM_CFM_W"]) * 0.0004719474432,
            "primary_airflow_target_m3_s": float(original["VAV_PM_CFM_SP_W"]) * 0.0004719474432,
            "discharge_airflow_m3_s": float(original["VAV_DA_CFM_W"]) * 0.0004719474432,
            "reheat_command_percent": float(original["RH_VLV_DM_W"]) * 100,
            "reheat_feedback_percent": float(original["RH_VLV_W"]) * 100,
            "terminal_discharge_temperature_C": (float(original["VAV_DAT_W"]) - 32) * 5 / 9,
            "published_terminal_fan_status": float(original["VAV_FAN_CS_W"]),
            "published_system_mode": float(original["SYS_CTL"]),
        }
        if set(encoded) != {"source_timestamp_unqualified", *expected}:
            raise ValueError("FPU observations contain missing/extra or inferred assessment fields")
        if any(encoded[key] != value or float(si[key]) != value for key, value in expected.items()):
            raise ValueError("FPU SI observation differs from the published raw point")
    return len(raw)


if __name__ == "__main__":
    print(f"FPU: {validate()} source-pinned raw/SI rows; no assessment fields")
