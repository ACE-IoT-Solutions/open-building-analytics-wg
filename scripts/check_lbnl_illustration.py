"""Check immutable LBNL illustration crops and their declared display conversions."""

import csv
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "web/public/datasets/lbnl-sdahu"


def check():
    manifest = json.loads((DATA / "manifest.json").read_text())
    for name, expected in manifest["artifacts"].items():
        actual = hashlib.sha256((DATA / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Changed illustration artifact: {name}")
    timestamps = []
    for kind in ("fault", "baseline"):
        with (DATA / f"{kind}-raw-source-slice.csv").open(newline="") as stream:
            raw = list(csv.DictReader(stream))
        with (DATA / f"{kind}-plot-observations.csv").open(newline="") as stream:
            plot = list(csv.DictReader(stream))
        if len(raw) != 240 or len(plot) != 240:
            raise ValueError("Illustration must retain both complete 240-row crops")
        first = datetime.fromisoformat(raw[0]["Datetime"])
        times = []
        for index, (source, row) in enumerate(zip(raw, plot, strict=True)):
            now = datetime.fromisoformat(source["Datetime"])
            if now.tzinfo is not None or row["source_timestamp_unqualified"] != source["Datetime"]:
                raise ValueError("Source clock must stay literal and offset-free")
            elapsed = (now - first).total_seconds()
            if elapsed != index * 60:
                raise ValueError("Unexpected source sampling interval")
            times.append(source["Datetime"])
            expected = {
                "elapsed_seconds": elapsed,
                "supply_temperature_F": float(source["SA_TEMP"]),
                "supply_temperature_C": (float(source["SA_TEMP"]) - 32) * 5 / 9,
                "supply_setpoint_F": float(source["SA_TEMPSPT"]),
                "supply_setpoint_C": (float(source["SA_TEMPSPT"]) - 32) * 5 / 9,
                "cooling_command_percent": 100 * float(source["CHWC_VLV_DM"]),
                "cooling_feedback_percent": 100 * float(source["CHWC_VLV"]),
                "supply_fan_status": float(source["SF_SPD_DM"]),
            }
            if set(row) != {"source_timestamp_unqualified", *expected}:
                raise ValueError("Unexpected illustration channel or fabricated output")
            for name, value in expected.items():
                if not math.isclose(float(row[name]), value, rel_tol=0, abs_tol=1e-12):
                    raise ValueError(f"Incorrect conversion: {kind}/{index}/{name}")
        timestamps.append(times)
    if timestamps[0] != timestamps[1]:
        raise ValueError("Baseline and scenario clocks must align literally")
    print("LBNL illustration: four hashes, two 240-row crops, units and source clocks checked")


if __name__ == "__main__":
    check()
