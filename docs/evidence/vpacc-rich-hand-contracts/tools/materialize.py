"""Copy pinned legacy literals and expand authored RLE; never evaluate observations.

No observation file is opened here. No error, score, CUSUM, threshold, branch,
peak, crossing, aggregate or summary is calculated. Scientific facts are data in
hand/*.json, frozen before this serializer existed or ran.
"""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BASE = Path(__file__).resolve().parents[1]
VERSION = "oba-vpacc-diagnostics-v1"


def read(path):
    return json.loads(path.read_text())


def expand(spec, palette):
    if isinstance(spec, dict):
        if set(spec) != {"length", "default", "literalOverrides"}:
            raise ValueError("Unknown sparse literal encoding")
        result = [deepcopy(spec["default"]) for _ in range(spec["length"])]
        for position, value in spec["literalOverrides"].items():
            result[int(position)] = deepcopy(value)
        return result
    result = []
    for segment in spec:
        if set(segment) == {"repeat", "count"}:
            result.extend(deepcopy(segment["repeat"]) for _ in range(segment["count"]))
        elif set(segment) == {"values"}:
            result.extend(deepcopy(segment["values"]))
        elif set(segment) == {"palette", "start", "count"}:
            source = palette[segment["palette"]]
            start, count = segment["start"], segment["count"]
            selected = source[start : start + count]
            if len(selected) != count:
                raise ValueError("Literal palette slice has wrong length")
            result.extend(deepcopy(selected))
        else:
            raise ValueError("Unknown literal run encoding")
    return result


def project(root, record, palette):
    path = root / record["legacyExpected"]
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != record["legacyExpectedSha256"]:
        raise ValueError("Pinned legacy literal changed")
    output = json.loads(data)
    if "nativeErrorPath" in record:
        if "error" not in output or "series" in record:
            raise ValueError("Refusal cannot manufacture rich arrays")
        output["error"]["path"] = record["nativeErrorPath"]
        return output
    if len(output["raw"]) != record["rows"]:
        raise ValueError("Declared hand row membership differs from literal projection")
    if set(record["series"]) != {
        "error",
        "normalizedScore",
        "rowReason",
        "resetReasons",
        "occupiedState",
        "occupiedElapsedMicroseconds",
        "upperCrossing",
        "lowerCrossing",
    }:
        raise ValueError("Only explicitly authored new series may be copied")
    if set(record["aggregates"]) != {
        "upperPeak",
        "lowerPeak",
        "upperCrossingCount",
        "lowerCrossingCount",
        "unknownOccupancySeconds",
        "validSampleCount",
    }:
        raise ValueError("Only explicitly authored aggregate literals may be copied")
    diagnostics = output["diagnostics"]
    diagnostics["diagnosticsVersion"] = VERSION
    for field, runs in record["series"].items():
        diagnostics[field] = expand(runs, palette)
        if len(diagnostics[field]) != record["rows"]:
            raise ValueError(f"{field}: authored literal length differs")
    diagnostics.update(deepcopy(record["aggregates"]))
    return output


def main():
    palette = read(BASE / "hand/clock-literals.json")
    records = sorted((BASE / "hand").glob("*/*.json"))
    for source in records:
        record = read(source)
        case = Path(record["case"])
        if case.is_absolute() or ".." in case.parts:
            raise ValueError("Expected a relative hand identity")
        target = BASE / "_generated/expected" / case.with_suffix(".json")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            json.dumps(
                project(ROOT, record, palette), indent=2, ensure_ascii=False, allow_nan=False
            )
            + "\n"
        )
    print(f"Copied/expanded {len(records)} hand literal records; no evaluation")


if __name__ == "__main__":
    main()
