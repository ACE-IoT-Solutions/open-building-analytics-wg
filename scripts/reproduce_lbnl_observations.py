"""Reproduce frozen LBNL crops from user-supplied, checksum-pinned annual members.

No download, timezone inference, model execution or fault assessment is performed.
"""

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path

import pandas as pd

from scripts.check_lbnl_observations import ACTUATORS, DATA, TEMPERATURES


def reproduce(members, out):
    cases = json.loads((DATA / "index.json").read_text())["cases"]
    requests = {}
    for case in cases:
        folder = DATA / case["id"]
        manifest = json.loads((folder / "manifest.json").read_text())
        for kind in ("fault", "baseline"):
            record = manifest["faultMember"] if kind == "fault" else manifest["baseline"]
            name = Path(record["member"]).name if kind == "fault" else "AHU_annual.csv"
            requests.setdefault(name, []).append((case["id"], kind, manifest, record))
    outputs = {}
    for name, wanted in requests.items():
        digest = hashlib.sha256()
        selected = {(case, kind): bytearray() for case, kind, _, _ in wanted}
        with (members / name).open("rb") as stream:
            header = bytes(next(stream))
            digest.update(header)
            for value in selected.values():
                value.extend(header)
            for line in stream:
                digest.update(line)
                stamp = line.split(b",", 1)[0].decode("ascii")
                for case, kind, manifest, _ in wanted:
                    span = manifest["selection"]
                    if span["startSourceClock"] <= stamp <= span["endSourceClock"]:
                        selected[case, kind].extend(line)
        if any(digest.hexdigest() != record["sha256"] for _, _, _, record in wanted):
            raise ValueError(f"Annual member SHA256 mismatch: {name}")
        outputs.update(selected)
    for (case, kind), content in outputs.items():
        folder = DATA / case
        raw_name = f"{kind}-raw-source-slice.csv"
        if bytes(content) != (folder / raw_name).read_bytes():
            raise ValueError(f"Literal crop differs: {case}/{kind}")
        frame = pd.read_csv(BytesIO(content))
        clocks = pd.to_datetime(frame.Datetime)
        columns = {
            "source_timestamp_unqualified": frame.Datetime,
            "elapsed_seconds": (clocks - clocks.iloc[0]).dt.total_seconds(),
        }
        for label, name in TEMPERATURES.items():
            columns[label + "_F"] = frame[name]
            columns[label + "_C"] = (frame[name] - 32) * 5 / 9
        for label, name in ACTUATORS.items():
            columns[label + "_percent"] = 100 * frame[name]
        columns["supply_fan_status"] = frame.SF_SPD_DM
        plot = pd.DataFrame(columns).to_csv(index=False).encode()
        plot_name = f"{kind}-plot-observations.csv"
        if plot != (folder / plot_name).read_bytes():
            raise ValueError(f"Converted crop differs: {case}/{kind}; check pinned pandas version")
        if out:
            target = out / case
            target.mkdir(parents=True, exist_ok=True)
            (target / raw_name).write_bytes(content)
            (target / plot_name).write_bytes(plot)
    print(
        f"Reproduced 12 byte-identical CSVs from three SHA256-verified annual members; pandas{pd.__version__}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--members", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    reproduce(args.members, args.out)
