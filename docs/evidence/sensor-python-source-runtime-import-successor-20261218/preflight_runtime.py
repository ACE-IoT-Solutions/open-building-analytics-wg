"""UNEXECUTED import/metadata preflight; no clock, detector or source-oracle calls."""

import argparse
import hashlib
from importlib import import_module
import json
import os
from pathlib import Path
import sys
import warnings


SUCCESSOR = Path(__file__).parent
HERE = SUCCESSOR.parent / "sensor-python-source-runtime-prototype-20261218"
TARGET = Path("/tmp/oba-sensor-native-source-runtime-prototype-first-20261218")


def ledger(root):
    rows = {}
    for path in sorted(root.rglob("*")):
        assert not path.is_symlink(), str(path)
        if path.is_file():
            raw = path.read_bytes()
            rows[path.relative_to(root).as_posix()] = {
                "sha256": hashlib.sha256(raw).hexdigest(),
                "bytes": len(raw),
                "mode": path.stat().st_mode & 0o777,
            }
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--go", required=True)
    args = parser.parse_args()
    assert args.go == "ROOT_REVIEWED_SOURCE_RUNTIME_PREFLIGHT"
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization == 0 and not sys.flags.ignore_environment
    assert "pandas" not in sys.modules and "numpy" not in sys.modules
    assert "zoneinfo" not in sys.modules
    dependencies = TARGET / "dependencies"
    data = TARGET / "owned-tzif"
    out = TARGET / "import-preflight-environment-corrected1"
    out.mkdir(exist_ok=False)
    expected = json.loads((HERE / "_generated/runtime-MANIFEST.json").read_bytes())
    before = ledger(dependencies)
    (out / "dependencies-before.json").write_text(json.dumps(before, indent=2) + "\n")
    assert before == expected
    data_before = ledger(data)
    (out / "data-before.json").write_text(json.dumps(data_before, indent=2) + "\n")
    inventory = json.loads(
        Path(
            "/tmp/oba-sensor-timezone-components-first-20261218/campaign-first/source/data-before.json"
        ).read_bytes()
    )[0]
    expected_data = {
        name: {"sha256": row["sha256"], "bytes": row["bytes"], "mode": 0o444}
        for name, row in inventory["members"].items()
    }
    assert data_before == expected_data
    plan = json.loads((HERE / "_generated/construction-before.json").read_bytes())
    assert (
        hashlib.sha256((HERE / "preflight_runtime.py").read_bytes()).hexdigest()
        == plan["metadataPreflightSourceSha256"]
    )
    assert (
        hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        == json.loads((SUCCESSOR / "import-before.json").read_bytes())["sourceSha256"]
    )
    for name, expected_input in plan["inputs"].items():
        body = Path(name).read_bytes()
        assert (
            len(body) == expected_input["bytes"]
            and hashlib.sha256(body).hexdigest() == expected_input["sha256"]
        ), name
    sdk_expected = json.loads(
        Path(
            "/tmp/oba-sensor-duration-default-artifact-corrected1-20261218/installed-package-ledger.json"
        ).read_bytes()
    )
    sdk_before = ledger(TARGET / "site-default/open_building_analytics")
    assert set(sdk_before) == set(sdk_expected)
    assert all(
        all(sdk_before[name][key] == row[key] for key in ["bytes", "sha256"])
        for name, row in sdk_expected.items()
    )
    (out / "sdk-before.json").write_text(json.dumps(sdk_before, indent=2) + "\n")
    expected_environment = plan["environmentForLaterFreshProcesses"]
    startup_environment = {
        "expectedKeysActualValues": {name: os.environ.get(name) for name in expected_environment},
        "unexpectedKeyNamesOnly": sorted(set(os.environ) - set(expected_environment)),
        "unexpectedValuesMetadataOnly": {
            name: {
                "bytes": len(os.fsencode(os.environ[name])),
                "sha256": hashlib.sha256(os.fsencode(os.environ[name])).hexdigest(),
            }
            for name in sorted(set(os.environ) - set(expected_environment))
        },
        "flags": repr(sys.flags),
        "executable": sys.executable,
    }
    (out / "environment-before-assertions.json").write_text(
        json.dumps(startup_environment, indent=2) + "\n"
    )
    assert all(os.environ.get(name) == value for name, value in expected_environment.items())
    assert set(os.environ) - set(expected_environment) <= {"LC_CTYPE", "__CF_USER_TEXT_ENCODING"}
    if "__CF_USER_TEXT_ENCODING" in os.environ:
        assert startup_environment["unexpectedValuesMetadataOnly"]["__CF_USER_TEXT_ENCODING"] == {
            "bytes": 13,
            "sha256": "bfea86ae0b123713ac5b1af20b2dd4ead4f0bb81822ed654e80347e6fa420f3b",
        }
    assert os.environ.get("LC_CTYPE", "C") in {"C", "UTF-8", "C.UTF-8"}
    assert "PYTHONPATH" not in os.environ and "PYTHONHOME" not in os.environ
    sys.path[:0] = [str(TARGET / "site-default"), str(dependencies)]
    events = []
    audit_stream = (out / "audit-first.jsonl").open("x")

    def record(event):
        events.append(event)
        audit_stream.write(json.dumps(event) + "\n")
        audit_stream.flush()

    def audit(event, details):
        if event == "import":
            name = str(details[0])
            record({"event": event, "module": name})
            if name.startswith(("open_fdd", "open_building_analytics.sensor_sweeps.engine")):
                raise AssertionError("No detector or original source import in preflight")
        if event == "open":
            record({"event": event, "path": str(details[0])})
        if event.startswith(("socket.", "subprocess.", "os.system")):
            raise AssertionError("No network/subprocess in import preflight")

    sys.addaudithook(audit)
    with warnings.catch_warnings(record=True) as observed:
        warnings.simplefilter("always")
        np = import_module("numpy")
        pd = import_module("pandas")
        du = import_module("dateutil")
        zi = import_module("zoneinfo")
        tzpath = import_module("dateutil.tz._tzpath")
        metadata = {
            "versions": {
                "numpy": np.__version__,
                "pandas": pd.__version__,
                "dateutil": du.__version__,
            },
            "moduleOrigins": {m.__name__: m.__file__ for m in [np, pd, du]},
            "numpyGeterr": np.geterr(),
            "pandasOptions": {
                name: pd.get_option(name)
                for name in [
                    "mode.copy_on_write",
                    "future.infer_string",
                    "mode.string_storage",
                    "compute.use_bottleneck",
                    "compute.use_numexpr",
                    "compute.use_numba",
                ]
            },
            "zoneinfoTZPATH": list(zi.TZPATH),
            "dateutilTZPATH": list(tzpath.TZPATH),
            "integerLimit": sys.get_int_max_str_digits(),
            "integerInfo": repr(sys.int_info),
            "flags": repr(sys.flags),
            "python": sys.version,
            "executable": sys.executable,
            "sysPath": list(sys.path),
            "cleanEnvironment": {name: os.environ.get(name) for name in expected_environment},
            "startupEnvironmentMetadata": startup_environment,
            "warnings": [],
        }
    metadata["warnings"] = [
        {
            "class": type(w.message).__module__ + "." + type(w.message).__name__,
            "message": str(w.message),
        }
        for w in observed
    ]
    # Save complete actual import/option metadata before any expectation checks.
    (out / "actual-first.json").write_text(json.dumps(metadata, indent=2) + "\n")
    (out / "audit-first.json").write_text(json.dumps(events, indent=2) + "\n")
    assert metadata["versions"] == {"numpy": "2.5.5", "pandas": "3.1.2", "dateutil": "4.0.0"}
    assert all(
        Path(m.__file__).resolve().is_relative_to(dependencies.resolve()) for m in [np, pd, du]
    )
    assert metadata["zoneinfoTZPATH"] == metadata["dateutilTZPATH"] == [str(data)]
    expected_options = json.loads((HERE / "_generated/options-preflight-plan.json").read_bytes())[
        "sourceCodeDefaultFacts"
    ]
    assert all(metadata["pandasOptions"][name] == value for name, value in expected_options.items())
    assert ledger(dependencies) == before and ledger(data) == data_before
    assert ledger(TARGET / "site-default/open_building_analytics") == sdk_before
    (out / "dependencies-after.json").write_text(json.dumps(ledger(dependencies), indent=2) + "\n")
    (out / "data-after.json").write_text(json.dumps(ledger(data), indent=2) + "\n")
    (out / "complete.json").write_text(
        json.dumps(
            {
                "scope": "IMPORT_METADATA_ONLY",
                "dependencyFilesZeroDrift": len(before),
                "dataFilesZeroDrift": len(data_before),
                "kernelCalls": 0,
                "explicitClockConstructorCalls": 0,
                "pandasImportIntrinsicUtcInitializationDistinct": True,
                "sourceOracleImports": 0,
            },
            indent=2,
        )
        + "\n"
    )
    print("Source-runtime import metadata preflight complete; evaluation remains held")


if __name__ == "__main__":
    main()
