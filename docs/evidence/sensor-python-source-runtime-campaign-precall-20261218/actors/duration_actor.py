"""Unexecuted native-helper components; no Source method or detector calls."""

import argparse
import hashlib
from importlib import util
import json
import math
from pathlib import Path
import pickle
import struct
import sys
import warnings

CONTROL_SHA = "e60306baded4e69068a17b2b9dcb484beb051655407e0543e6aa5643bb1ec26f"


def ledger(root):
    result = {}
    for path in sorted(root.rglob("*")):
        assert not path.is_symlink(), str(path)
        if path.is_file():
            body = path.read_bytes()
            result[path.relative_to(root).as_posix()] = {
                "sha256": hashlib.sha256(body).hexdigest(),
                "bytes": len(body),
                "mode": path.stat().st_mode & 0o777,
            }
    return result


def metadata_equal(actual, expected):
    if type(actual) is not type(expected):
        return False
    if type(expected) is float:
        return struct.pack(">d", actual) == struct.pack(">d", expected)
    if type(expected) is dict:
        return actual.keys() == expected.keys() and all(
            metadata_equal(actual[key], expected[key]) for key in expected
        )
    if type(expected) is list:
        return len(actual) == len(expected) and all(
            metadata_equal(a, e) for a, e in zip(actual, expected, strict=True)
        )
    return actual == expected


def main():
    parser = argparse.ArgumentParser()
    for key in ["dependencies", "dependency-manifest", "helper", "controls", "out"]:
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--helper-sha256", required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization == 0
    assert hashlib.sha256(args.controls.read_bytes()).hexdigest() == CONTROL_SHA
    assert hashlib.sha256(args.helper.read_bytes()).hexdigest() == args.helper_sha256
    before = ledger(args.dependencies)
    assert before == json.loads(args.dependency_manifest.read_bytes())
    (args.out / "dependencies-before.json").write_text(json.dumps(before, indent=2) + "\n")
    opened = []

    def audit(event, details):
        if event == "import" and str(details[0]).startswith(
            ("open_fdd", "open_building_analytics")
        ):
            raise AssertionError("No Source or native detector package imports")
        if event.startswith(("socket.", "subprocess.", "os.system")):
            raise AssertionError("No network or child process in helper actor")
        if event == "open" and type(details[0]) is str:
            opened.append(details[0])

    sys.addaudithook(audit)
    sys.path.insert(0, str(args.dependencies))
    import numpy as np
    import pandas as pd

    spec = util.spec_from_file_location("owned_duration_helper", args.helper)
    helper = util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    groups = json.loads(args.controls.read_bytes())["groups"]
    assert [g["unit"] for g in groups] == ["s", "ms", "us", "ns"]
    (args.out / "runtime-before.json").write_text(
        json.dumps(
            {
                "version": sys.version,
                "executable": sys.executable,
                "numpy": np.__version__,
                "pandas": pd.__version__,
                "intLimit": sys.get_int_max_str_digits(),
                "numpyErrors": np.geterr(),
            },
            indent=2,
        )
        + "\n"
    )
    errors_before = np.geterr()
    count = 0
    try:
        with (args.out / "actual-first.jsonl").open("x") as output:
            for group in groups:
                ticks = np.asarray([int(t) for t in group["ticks"]], dtype="int64")
                ticks.flags.writeable = False
                storage = ticks.tobytes()
                labels = ["z", "a", "z", "label\0tail"]
                index_values = [labels[i % 4] for i in range(len(ticks))]
                index = pd.Index(index_values, dtype="object", name="index\0name")
                series = pd.Series(
                    ticks.view("timedelta64[" + group["unit"] + "]"),
                    index=index,
                    name="duration\0name",
                    copy=False,
                )
                attrs = {"owned": [None, True, -0.0], "unitWitness": group["unit"]}
                series.attrs = attrs
                series_before = series.array.asi8.tobytes()
                assert series_before == storage
                for route in ["raw", "series"]:
                    selected = args.out / (group["unit"] + "-" + route)
                    selected.mkdir()
                    (selected / "input-first.bin").write_bytes(storage)
                    (selected / "input-first.json").write_text(
                        json.dumps(
                            {
                                "unit": group["unit"],
                                "ticks": group["ticks"],
                                "actualDtype": str(ticks.dtype),
                                "readOnlyStorage": not ticks.flags.writeable,
                                "seriesUnit": np.datetime_data(series.dtype)[0],
                            }
                        )
                        + "\n"
                    )
                    with warnings.catch_warnings(record=True) as caught:
                        warnings.simplefilter("always")
                        actual = (
                            helper.total_seconds(ticks, group["unit"])
                            if route == "raw"
                            else helper.series_seconds(series)
                        )
                    # Preserve the actual object before projection/assertions.
                    (selected / "native-return.pickle").write_bytes(
                        pickle.dumps(actual, protocol=5)
                    )
                    values = actual if route == "raw" else actual.to_numpy(copy=False)
                    (selected / "actual-first.bin").write_bytes(values.tobytes())
                    record = {
                        "unit": group["unit"],
                        "route": route,
                        "dtype": str(values.dtype),
                        "values": [
                            {"bits": struct.pack(">d", float(v)).hex(), "nan": math.isnan(float(v))}
                            for v in values
                        ],
                        "warnings": [
                            {
                                "type": w.category.__module__ + "." + w.category.__name__,
                                "message": str(w.message),
                            }
                            for w in caught
                        ],
                    }
                    if route == "series":
                        record["packaging"] = {
                            "indexIdentityPreserved": actual.index is series.index,
                            "indexValues": actual.index.tolist(),
                            "indexName": actual.index.name,
                            "seriesName": actual.name,
                            "attrs": actual.attrs,
                            "sourceUnit": np.datetime_data(series.dtype)[0],
                            "allowsDuplicateLabels": actual.flags.allows_duplicate_labels,
                        }
                    (selected / "actual-first.json").write_text(json.dumps(record, indent=2) + "\n")
                    output.write(json.dumps(record) + "\n")
                    output.flush()
                    assert values.dtype == np.dtype("float64") and len(values) == len(
                        group["expected"]
                    )
                    for observed, expected in zip(record["values"], group["expected"], strict=True):
                        if expected["kind"] == "nan":
                            assert observed["nan"]
                        else:
                            assert (
                                not observed["nan"] and observed["bits"] == expected["sourceBits"]
                            )
                    assert not caught
                    if route == "series":
                        expected_packaging = {
                            "indexIdentityPreserved": True,
                            "indexValues": index_values,
                            "indexName": "index\0name",
                            "seriesName": "duration\0name",
                            "attrs": attrs,
                            "sourceUnit": group["unit"],
                            "allowsDuplicateLabels": True,
                        }
                        assert metadata_equal(record["packaging"], expected_packaging)
                    assert (
                        ticks.tobytes() == storage and series.array.asi8.tobytes() == series_before
                    )
                    count += len(values)
    finally:
        after = ledger(args.dependencies)
        (args.out / "dependencies-after.json").write_text(json.dumps(after, indent=2) + "\n")
        (args.out / "post.json").write_text(
            json.dumps(
                {
                    "dependenciesZeroDrift": after == before,
                    "numpyErrorsUnchanged": np.geterr() == errors_before,
                    "integerLimit": sys.get_int_max_str_digits(),
                    "opened": opened,
                },
                indent=2,
            )
            + "\n"
        )
    assert after == before and np.geterr() == errors_before and count == 160
    (args.out / "complete.json").write_text(
        json.dumps(
            {
                "helperCalls": 8,
                "observations": 160,
                "uniqueFrozenSourceElements": 80,
                "sourceMethodCalls": 0,
                "detectorCalls": 0,
                "nativeWiring": False,
                "primitiveAndSeriesPackagingOnly": True,
            }
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
