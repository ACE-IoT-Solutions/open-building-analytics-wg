"""Data-only public carrier derivation; imports no candidate or source detector."""

import argparse
from copy import deepcopy
import csv
import hashlib
import io
import json
from pathlib import Path
import struct

MANIFEST_SHA = "77cbc5962d24009723bdc48e7418ca8dde7bf6fab188a69b361fd1be39fdce54"


def pin(path):
    raw = path.read_bytes()
    return dict(path=str(path), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def equal(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is float:
        return struct.pack(">d", left) == struct.pack(">d", right)
    if type(left) is dict:
        return left.keys() == right.keys() and all(equal(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(
            equal(a, b) for a, b in zip(left, right, strict=True)
        )
    return left == right


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    assert pin(args.manifest)["sha256"] == MANIFEST_SHA
    manifest = json.loads(args.manifest.read_bytes())
    args.out.mkdir(exist_ok=False)
    rows = []
    for row in manifest["cases"]:
        original = {}
        for key in ["request", "expected"]:
            source = Path(row[key]["path"])
            assert pin(source) == row[key]
            original[key] = source.read_bytes()
        document = json.loads(original["request"])
        out = args.out / row["id"]
        out.mkdir(parents=True)
        (out / "request.json").write_bytes(original["request"])
        (out / "expected.json").write_bytes(original["expected"])
        record = dict(
            id=row["id"],
            ruleId=document["ruleId"],
            profileId=document["profileId"],
            original=row,
            request=pin(out / "request.json"),
            expected=pin(out / "expected.json"),
        )
        if len(document["frames"]) == 1:
            frame = document["frames"][0]
            key = "ticks" if frame["index"]["kind"] == "datetime" else "values"
            index_header = "__owned_index__"
            while index_header in frame["columns"]:
                index_header += "_"
            header = [index_header, *frame["columns"]]
            stream = io.StringIO(newline="")
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(header)
            for n, index in enumerate(frame["index"][key]):
                # Datetime wire indices are exact decimal strings. CSV's integer
                # token preserves their numerical clock, without binary64 projection.
                index_cell = index if key == "ticks" and index is not None else json.dumps(index)
                values = [
                    json.dumps(col["values"][n], ensure_ascii=True, allow_nan=False)
                    for col in frame["columns"].values()
                ]
                writer.writerow([index_cell, *values])
            raw = stream.getvalue().encode("utf-8")
            template = deepcopy(document)
            template_frame = template["frames"][0]
            template_frame["index"][key] = []
            for col in template_frame["columns"].values():
                col["values"] = []
            config = dict(
                transportPolicyId="openfdd-sensor-tagged-csv-v1",
                requestTemplate=template,
                indexColumn=index_header,
            )
            config_bytes = (
                json.dumps(config, ensure_ascii=True, allow_nan=False, indent=2) + "\n"
            ).encode()
            # Independent stdlib framing reconstructs the original complete owned
            # request; no candidate framing/parser or scientific code is imported.
            recovered = deepcopy(template)
            recovered_frame = recovered["frames"][0]
            reader = csv.reader(io.StringIO(raw.decode("utf-8"), newline=""), strict=False)
            assert next(reader) == header
            for row_values in reader:
                assert len(row_values) == len(header)
                value = json.loads(row_values[0])
                if key == "ticks" and value is not None:
                    assert type(value) is int
                    value = str(value)
                recovered_frame["index"][key].append(value)
                for name, text in zip(header[1:], row_values[1:], strict=True):
                    recovered_frame["columns"][name]["values"].append(json.loads(text))
            assert equal(recovered, document), record["id"]
            (out / "input.csv").write_bytes(raw)
            (out / "configuration.json").write_bytes(config_bytes)
            record["csv"] = dict(
                input=pin(out / "input.csv"),
                configuration=pin(out / "configuration.json"),
                independentRecoveredRequestExactKindsAndBits=True,
            )
        else:
            assert len(document["frames"]) == 0
            record["csv"] = dict(
                notRepresentable="CSV contract requires one frame; empty batch remains JSON"
            )
        rows.append(record)
    result = dict(
        scope="PRECALL_DATA_ONLY_PUBLIC_CARRIERS_NO_CANDIDATE_CALLS",
        originalManifest=pin(args.manifest),
        cases=rows,
        jsonRequests=len(rows),
        csvRequests=sum("input" in r["csv"] for r in rows),
        scientificExpectedUnchanged=True,
        original124Replay=False,
    )
    (args.out / "MANIFEST.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            dict(
                json=result["jsonRequests"],
                csv=result["csvRequests"],
                manifest=pin(args.out / "MANIFEST.json"),
            )
        )
    )


if __name__ == "__main__":
    main()
