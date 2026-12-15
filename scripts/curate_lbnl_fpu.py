"""Reproduce one source-pinned FPU observation crop; unit conversion only, never VPACC."""

import argparse
import csv
from datetime import datetime
import hashlib
import io
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MEMBER_SHA = "180a7c2ad9b62b77fe0aa9989d5a3fb36bb7abb474019f765a0e27fdee15c0fa"
MEMBER = "LBNL_FDD_Data_Sets_PFPU/PFPU_FaultFree.csv"
ARCHIVE = "https://fdddata.lbl.gov/data/Simulated_LBNL_FDD_Data_Sets_FPU/LBNL_FDD_Data_Sets_FPU.zip"
START = "01/02/2018 06:00"
END = "01/02/2018 09:59"


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(1024 * 1024):
            checksum.update(block)
    return checksum.hexdigest()


def build(member):
    if digest(member) != MEMBER_SHA:
        raise ValueError("FPU member does not match its independently acquired exact source pin")
    selected, indices = [], []
    with member.open("rb") as stream:
        header = stream.readline()
        for index, line in enumerate(stream):
            token = line.split(b",", 1)[0].decode("ascii")
            if token == START or selected:
                selected.append(line)
                indices.append(index)
                if len(selected) > 240:
                    raise ValueError(
                        "Pinned crop endpoint not found within its bounded observation count"
                    )
                if token == END:
                    break
    if len(selected) != 240 or indices != list(range(indices[0], indices[0] + 240)):
        raise ValueError("FPU crop must contain its exact 240 consecutive source observations")
    raw = header + b"".join(selected)
    rows = list(csv.DictReader(io.StringIO(raw.decode("ascii"))))
    observations: list[dict[str, str | int | float]] = []
    origin = datetime.strptime(START, "%m/%d/%Y %H:%M")
    for index, row in enumerate(rows):
        stamp = datetime.strptime(row["Datetime"], "%m/%d/%Y %H:%M")
        if (stamp - origin).total_seconds() != index * 60:
            raise ValueError("Source crop cadence differs; do not invent interpolated observations")

        def number(column):
            value = float(row[column])
            if not math.isfinite(value):
                raise ValueError(f"Nonfinite source observation: {column}")
            return value

        def celsius(column):
            return (number(column) - 32) * 5 / 9

        observations.append(
            {
                "source_timestamp_unqualified": row["Datetime"],
                "elapsed_seconds": index * 60,
                "zone_temperature_C": celsius("RM_TEMP_W"),
                "zone_heating_target_C": celsius("RMHTGSPT_W"),
                "zone_cooling_target_C": celsius("RMCLGSPT_W"),
                "primary_airflow_m3_s": number("VAV_PM_CFM_W") * 0.0004719474432,
                "primary_airflow_target_m3_s": number("VAV_PM_CFM_SP_W") * 0.0004719474432,
                "discharge_airflow_m3_s": number("VAV_DA_CFM_W") * 0.0004719474432,
                "reheat_command_percent": number("RH_VLV_DM_W") * 100,
                "reheat_feedback_percent": number("RH_VLV_W") * 100,
                "terminal_discharge_temperature_C": celsius("VAV_DAT_W"),
                "published_terminal_fan_status": number("VAV_FAN_CS_W"),
                "published_system_mode": number("SYS_CTL"),
            }
        )
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, fieldnames=list(observations[0]))
    writer.writeheader()
    writer.writerows(observations)
    files = {
        "raw.csv": raw,
        "observations.csv": text.getvalue().encode(),
        "observations.json": (
            "[\n"
            + ",\n".join(json.dumps(row, separators=(",", ":")) for row in observations)
            + "\n]\n"
        ).encode(),
    }
    manifest = {
        "id": "lbnl-fpu-observational-west-faultfree",
        "status": "source observation only; no VPACC assessment or commissioned baseline",
        "source": {
            "doi": "10.25984/1881324",
            "landingPage": "https://faultdetection.lbl.gov/dataset/simulated-fpu/",
            "licenceEvidence": "https://catalog.data.gov/dataset/lbnl-fault-detection-and-diagnostics-datasets",
            "licence": "CC-BY-4.0",
            "attribution": "Lawrence Berkeley National Laboratory and Drexel University, LBNL FDD Data Sets, 2022",
            "archiveUrl": ARCHIVE,
            "archiveBytes": 2192058781,
            "archiveWholeSha256": None,
            "archiveWholeHashClaim": False,
            "httpEtag": '"82a8299d-5ea63c0a2deb6"',
            "member": MEMBER,
            "memberBytes": 292837167,
            "memberSha256": MEMBER_SHA,
            "memberCrc32": "e7e60201",
            "compressedBytes": 32719915,
            "acquiredRange": [54, 32720040],
            "acquiredRangeSha256": "e05c51222369b9af7e09302f2bf1463802366a97b25e64d34a73500cb961c0fc",
        },
        "selection": {
            "zoneSuffix": "_W",
            "sourceClockStart": START,
            "sourceClockEnd": END,
            "sourceDataRowIndicesZeroBased": [indices[0], indices[-1]],
            "observations": len(rows),
            "clock": "Original offset-free labels; no UTC or time-zone qualification asserted",
            "elapsed": "Verified adjacent one-minute source cadence, relative to the selected first observation",
        },
        "conversion": {
            "absoluteTemperature": "(F-32)*5/9 degrees C",
            "volumeFlow": "CFM*0.0004719474432 m3/s",
            "commandAndFeedback": "fraction*100 percent, separately retained",
            "normalizedErrorsOrCusum": "none; no calibration, predicate or statistical fitting",
        },
        "limits": [
            "HVACSIM+ parallel fan-powered topology differs from the governing pressure-independent throttling box.",
            "Primary and discharge flow remain distinct; these are not interchangeable VPACC role bindings.",
            "System mode and fan status do not become terminal occupied truth.",
            "Terminal discharge temperature does not provide a qualified entering-air reference or exact coil port.",
            "Published fault-free filename is scenario metadata, not a VPACC healthy verdict or training baseline.",
            "No UTC, commissioned calibration, inferred role, native fault series or assessment summary is produced.",
        ],
        "files": {
            name: {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
            for name, data in files.items()
        },
        "reproducer": {
            "path": "scripts/curate_lbnl_fpu.py",
            "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        },
    }
    files["manifest.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--member", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=ROOT / "web/public/datasets/lbnl-fpu")
    parser.add_argument("--check", action="store_true", help="Read-only exact crop/drift check")
    args = parser.parse_args()
    files = build(args.member)
    if args.check:
        if any(
            not (args.out / name).is_file() or (args.out / name).read_bytes() != data
            for name, data in files.items()
        ):
            raise SystemExit("Stale FPU observation assets; reproduce from the exact pinned member")
    else:
        args.out.mkdir(parents=True, exist_ok=True)
        for name, data in files.items():
            (args.out / name).write_bytes(data)
    print("FPU: 240 exact raw/SI observation rows; no native assessment or UTC inference")


if __name__ == "__main__":
    main()
