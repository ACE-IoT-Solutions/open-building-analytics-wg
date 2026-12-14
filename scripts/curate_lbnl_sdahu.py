"""Reproduce the attributed illustration from complete, independently downloaded source members.

Run with the pinned baseline and coi_stuck_025 annual CSVs; this script neither downloads data
nor assigns a timezone, state, expected rule result or served-group mode history.
"""

import argparse
import hashlib
from pathlib import Path

import pandas as pd

PINNED = {
    "baseline": "13a61e5b3e62dcf214b387dc57632073a8044c794eb8102d90d074aa80702d8b",
    "fault": "e2e7eb27f1bc22f666e43c3ca31cea4000b9344c74046469dc530d7dcf500b21",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--fault", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for kind in ("baseline", "fault"):
        source = getattr(args, kind)
        with source.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != PINNED[kind]:
            raise ValueError(f"Unrecognized complete member: {kind}")
        target = args.out / f"{kind}-raw-source-slice.csv"
        with source.open("rb") as stream, target.open("wb") as output:
            output.write(next(stream))
            for line in stream:
                stamp = line.split(b",", 1)[0].decode()
                if "2018-07-05 06:01:00" <= stamp <= "2018-07-05 10:00:00":
                    output.write(line)
        frame = pd.read_csv(target)
        times = pd.to_datetime(frame.Datetime)
        if len(frame) != 240 or not (times.diff().dropna() == pd.Timedelta(seconds=60)).all():
            raise ValueError("Unexpected source window")
        pd.DataFrame(
            {
                "source_timestamp_unqualified": frame.Datetime,
                "elapsed_seconds": (times - times.iloc[0]).dt.total_seconds(),
                "supply_temperature_F": frame.SA_TEMP,
                "supply_temperature_C": (frame.SA_TEMP - 32) * 5 / 9,
                "supply_setpoint_F": frame.SA_TEMPSPT,
                "supply_setpoint_C": (frame.SA_TEMPSPT - 32) * 5 / 9,
                "cooling_command_percent": 100 * frame.CHWC_VLV_DM,
                "cooling_feedback_percent": 100 * frame.CHWC_VLV,
                "supply_fan_status": frame.SF_SPD_DM,
            }
        ).to_csv(args.out / f"{kind}-plot-observations.csv", index=False)
    print(f"Reproduced four source/converted crops in {args.out}")


if __name__ == "__main__":
    main()
