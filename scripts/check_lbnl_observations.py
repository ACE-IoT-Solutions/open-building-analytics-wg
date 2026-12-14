"""Verify immutable paired LBNL observations without evaluating any fault predicate."""

import csv
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "web/public/datasets/lbnl-sdahu-extended"
TEMPERATURES = {
    "supply_temperature": "SA_TEMP",
    "supply_setpoint": "SA_TEMPSPT",
    "mixed_temperature": "MA_TEMP",
    "outdoor_temperature": "OA_TEMP",
    "return_temperature": "RA_TEMP",
}
ACTUATORS = {
    "cooling_command": "CHWC_VLV_DM",
    "cooling_feedback": "CHWC_VLV",
    "outdoor_damper_command": "OA_DMPR_DM",
    "outdoor_damper_feedback": "OA_DMPR",
    "return_damper_command": "RA_DMPR_DM",
    "return_damper_feedback": "RA_DMPR",
}


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def check():
    index = json.loads((DATA / "index.json").read_text())
    for case in index["cases"]:
        folder = DATA / case["id"]
        manifest = json.loads((folder / "manifest.json").read_text())
        if manifest["relatedConditions"] != case["conditions"]:
            raise ValueError("Illustration condition mapping drift")
        for name, expected in manifest["artifacts"].items():
            content = (folder / name).read_bytes()
            if (
                len(content) != expected["bytes"]
                or hashlib.sha256(content).hexdigest() != expected["sha256"]
            ):
                raise ValueError(f"Illustration hash/size mismatch: {case['id']}/{name}")
        clocks = []
        for kind in ("fault", "baseline"):
            raw = rows(folder / f"{kind}-raw-source-slice.csv")
            plot = rows(folder / f"{kind}-plot-observations.csv")
            if len(raw) != 240 or len(plot) != 240:
                raise ValueError("Illustration crop must retain all 240 observations")
            first = datetime.fromisoformat(raw[0]["Datetime"])
            for position, (source, output) in enumerate(zip(raw, plot, strict=True)):
                now = datetime.fromisoformat(source["Datetime"])
                if (
                    now.tzinfo is not None
                    or output["source_timestamp_unqualified"] != source["Datetime"]
                ):
                    raise ValueError("Source clock must stay literal and offset-free")
                elapsed = (now - first).total_seconds()
                if elapsed != position * 60:
                    raise ValueError("Unexpected observation cadence")
                expected = {
                    "elapsed_seconds": elapsed,
                    "supply_fan_status": float(source["SF_SPD_DM"]),
                }
                for label, column in TEMPERATURES.items():
                    value = float(source[column])
                    expected[label + "_F"] = value
                    expected[label + "_C"] = (value - 32) * 5 / 9
                for label, column in ACTUATORS.items():
                    expected[label + "_percent"] = 100 * float(source[column])
                if set(output) != {"source_timestamp_unqualified", *expected}:
                    raise ValueError("Unexpected channel or manufactured assessment output")
                for name, value in expected.items():
                    actual = float(output[name])
                    if not math.isfinite(actual) or not math.isclose(
                        actual, value, rel_tol=0, abs_tol=1e-12
                    ):
                        raise ValueError(
                            f"Incorrect conversion: {case['id']}/{kind}/{position}/{name}"
                        )
            stamps = [row["Datetime"] for row in raw]
            if (
                stamps[0] != manifest["selection"]["startSourceClock"]
                or stamps[-1] != manifest["selection"]["endSourceClock"]
            ):
                raise ValueError("Source selection extent mismatch")
            clocks.append(stamps)
        if clocks[0] != clocks[1]:
            raise ValueError("Paired source-clock strings differ")
    print(
        "LBNL additional illustrations: 12 immutable CSV hashes, six 240-row crops, units and literal clocks checked"
    )


if __name__ == "__main__":
    check()
