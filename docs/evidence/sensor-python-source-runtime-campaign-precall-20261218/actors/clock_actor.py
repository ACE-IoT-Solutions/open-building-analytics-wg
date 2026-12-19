"""Unexecuted Source-library clock components; no SDK or original detectors."""

import argparse
from datetime import timezone
import hashlib
from importlib import import_module
from io import BytesIO
import json
from pathlib import Path
import sys
import traceback
import warnings

SOURCE_COMPONENT_EXCEPTIONS = (
    ValueError,
    TypeError,
    KeyError,
    IndexError,
    OverflowError,
    NotImplementedError,
)


def exception(error):
    return {
        "outcome": "exception",
        "sourceType": type(error).__module__ + "." + type(error).__qualname__,
        "message": str(error),
        "traceback": traceback.format_exc(),
    }


def main():
    parser = argparse.ArgumentParser()
    for name in ["dependencies", "data", "controls", "routes", "classification", "out"]:
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization == 0
    sys.path.insert(0, str(args.dependencies))
    audit = (args.out / "audit-first.jsonl").open("x")

    def hook(event, details):
        if event == "import":
            module = str(details[0])
            audit.write(json.dumps({"event": event, "module": module}) + "\n")
            audit.flush()
            assert not module.startswith(("open_fdd", "open_building_analytics"))
        if event == "open":
            audit.write(json.dumps({"event": event, "path": str(details[0])}) + "\n")
            audit.flush()
        assert not event.startswith(("socket.", "subprocess.", "os.system"))

    sys.addaudithook(hook)
    np = import_module("numpy")
    pd = import_module("pandas")
    zi = import_module("zoneinfo")
    tzfile = import_module("dateutil.tz").tzfile
    assert list(zi.TZPATH) == [str(args.data)]
    original = json.loads(args.controls.read_bytes())
    routes = json.loads(args.routes.read_bytes())["cases"]
    rows = [("known", row) for row in original["cases"]]
    rows += [("route", row) for row in routes]
    rows += [("discovery", row) for row in original["sourceGrammarDiscovery"]]
    assert len(rows) == 24
    provenance = json.loads(args.classification.read_bytes())["cases"]
    assert [entry["id"] for entry in provenance] == [row["id"] for _, row in rows]
    (args.out / "runtime.json").write_text(
        json.dumps(
            {
                "numpy": np.__version__,
                "pandas": pd.__version__,
                "numpyErrors": np.geterr(),
                "integerLimit": sys.get_int_max_str_digits(),
                "zoneinfoTZPATH": list(zi.TZPATH),
                "flags": repr(sys.flags),
            },
            indent=2,
        )
        + "\n"
    )
    count = 0
    with (args.out / "actual-first.jsonl").open("x") as stream:
        for (scope, row), lineage in zip(rows, provenance, strict=True):
            selected = args.out / row["id"]
            selected.mkdir()
            (selected / "request.json").write_text(json.dumps(row, indent=2) + "\n")
            ticks = np.array([int(tick) for tick in row["ticks"]], dtype="int64")
            ticks.flags.writeable = False
            raw = ticks.tobytes()
            (selected / "input.bin").write_bytes(raw)
            route = row.get("route", row.get("adapter", "named-string"))
            provider = row.get("sourceTimezone", row.get("timezone"))
            resource = None
            construction = "NAMED_STRING_USING_OWNED_STARTUP_LOOKUP"
            if route in {"named", "zoneinfo-from-file", "dateutil_file", "dateutil-from-file"}:
                path = args.data / row["key"]
                tzif = path.read_bytes()
                resource = {
                    "readPath": str(path),
                    "bytes": len(tzif),
                    "sha256": hashlib.sha256(tzif).hexdigest(),
                }
            if route in {"named", "zoneinfo-from-file"}:
                provider = zi.ZoneInfo.from_file(BytesIO(tzif), key=row["key"])
                construction = "OWNED_ZONEINFO_FROM_FILE_NOT_CACHED_NAMED"
            elif route in {"dateutil_file", "dateutil-from-file"}:
                # The display filename is identity data, never the opened path.
                provider = tzfile(
                    BytesIO(tzif),
                    filename=row["sourceDisplayFilename"],
                    key=row["key"],
                )
                construction = "OWNED_DATEUTIL_BYTESIO_WITH_SOURCE_DISPLAY_FILENAME_AND_KEY"
            elif route == "utc":
                provider = timezone.utc
                construction = "DATETIME_TIMEZONE_UTC"
            record = {
                "id": row["id"],
                "scope": scope,
                "route": route,
                "inputUnit": row["unit"],
                "callerTimezone": row.get("sourceTimezone", row.get("timezone")),
                "expectationProvenance": lineage,
                "providerConstruction": construction,
                "ownedProviderResource": resource,
            }
            index = None
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                try:
                    index = pd.DatetimeIndex(
                        ticks.view("datetime64[" + row["unit"] + "]"), tz=provider
                    )
                except SOURCE_COMPONENT_EXCEPTIONS as error:
                    record["constructor"] = exception(error)
                else:
                    # Persist actual storage and provider identity BEFORE boxing/rendering.
                    (selected / "actual-storage.bin").write_bytes(index.asi8.tobytes())
                    record["constructor"] = {
                        "outcome": "success",
                        "utcTicks": [str(int(t)) for t in index.asi8],
                        "unit": index.unit,
                        "dtype": str(index.dtype),
                        "isNaT": [bool(value) for value in index.isna()],
                        "providerClass": type(index.tz).__module__
                        + "."
                        + type(index.tz).__qualname__,
                        "providerKey": getattr(index.tz, "key", None),
                        "providerDisplay": str(index.tz),
                    }
                (selected / "constructor-first.json").write_text(
                    json.dumps(record, indent=2) + "\n"
                )
                if index is not None:
                    try:
                        record["boxedLabel"] = {
                            "outcome": "success",
                            "labels": [str(value) for value in index],
                        }
                    except SOURCE_COMPONENT_EXCEPTIONS as error:
                        record["boxedLabel"] = exception(error)
            record["warnings"] = [
                {
                    "sourceType": type(w.message).__module__ + "." + type(w.message).__qualname__,
                    "message": str(w.message),
                }
                for w in caught
            ]
            (selected / "actual-first.json").write_text(json.dumps(record, indent=2) + "\n")
            stream.write(json.dumps(record) + "\n")
            stream.flush()
            assert ticks.tobytes() == raw
            if scope != "discovery":
                expected = row["expected"]
                observed = record["constructor"]
                if expected.get("constructor") == "exception":
                    assert observed["outcome"] == "exception", row["id"]
                    for key in ["sourceType", "message"]:
                        assert observed[key] == expected[key], (row["id"], key)
                else:
                    assert observed["outcome"] == "success", row["id"]
                    assert observed["utcTicks"] == expected["utcTicks"], row["id"]
                    assert observed["unit"] == row["unit"], row["id"]
                    if "isNaT" in expected:
                        assert observed["isNaT"] == expected["isNaT"], row["id"]
                    if expected.get("callerKeyPreserved"):
                        assert observed["providerKey"] == row["key"], row["id"]
                    boxed = row.get("boxedLabel")
                    if type(boxed) is dict:
                        assert record["boxedLabel"]["outcome"] == boxed["outcome"]
                        for key in ["sourceType", "message"]:
                            assert record["boxedLabel"][key] == boxed[key], (row["id"], key)
                    elif boxed != "DISCOVERY_RECORD_ONLY":
                        assert record["boxedLabel"]["outcome"] == "success", row["id"]
            count += 1
            (args.out / "progress.json").write_text(json.dumps({"completed": count}) + "\n")
    assert count == 24
    (args.out / "complete.json").write_text(
        json.dumps(
            {
                "constructorRequests": count,
                "known": 12,
                "routeControls": 3,
                "discoveryObservations": 9,
                "sourceOracleCalls": 0,
                "detectorCalls": 0,
                "fullClockDomainQualification": False,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
