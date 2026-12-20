"""Capture actual installed Zone calls; retain raw values before hand comparison."""

import hashlib
import importlib.metadata
import json
from pathlib import Path
import pickle
import platform
import struct
import sys
import warnings


def typed(value):
    import numpy as np
    import pandas as pd

    name = type(value).__module__ + "." + type(value).__qualname__
    if isinstance(value, pd.Series):
        body = dict(
            name=typed(value.name),
            dtype=str(value.dtype),
            index=typed(value.index),
            values=[typed(v) for v in value.tolist()],
            attrs=typed(value.attrs),
        )
    elif isinstance(value, pd.Index):
        body = dict(
            name=typed(value.name), dtype=str(value.dtype), values=[typed(v) for v in value]
        )
    elif isinstance(value, pd.Timestamp):
        body = dict(value=value.isoformat(), unit=value.unit)
    elif isinstance(value, np.generic):
        body = dict(dtype=str(value.dtype), value=typed(value.item()))
    elif type(value) is float:
        body = struct.pack(">d", value).hex()
    elif type(value) is dict:
        body = [[typed(k), typed(v)] for k, v in value.items()]
    elif type(value) in (list, tuple):
        body = [typed(v) for v in value]
    elif type(value) in (str, bool, int, type(None)):
        body = value
    else:
        raise TypeError(f"Uncaptured result type: {name}")
    return dict(type=name, value=body)


def save(path, value):
    with path.open("x") as handle:
        json.dump(value, handle, indent=2, allow_nan=False)
        handle.write("\n")


def main():
    target, root, out = map(Path, sys.argv[1:])
    out.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(target))
    sys.path.append(str(root))
    import open_building_analytics as sdk
    import open_building_analytics.zone_comfort as installed
    import pandas as pd
    from conformance.zone_comfort import checked, membership
    from conformance.zone_comfort_compare import compare
    from conformance.zone_comfort_runtime import materialize

    capture_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    comparison_path = Path(compare.__code__.co_filename)
    comparison_sha = hashlib.sha256(comparison_path.read_bytes()).hexdigest()

    assert Path(sdk.__file__).resolve().is_relative_to(target.resolve())
    assert Path(installed.__file__).resolve().is_relative_to(target.resolve())
    manifest, _ = membership(root)
    rows, outcomes = [], []
    for case in manifest["cases"]:
        name = case["caseId"]
        request = checked(root, case["request"])
        expected = checked(root, case["expected"])
        save(out / (name + ".request.json"), request)
        installed.preflight(request["ruleId"])
        inp, binding = request["input"], request["bindingRecipe"]
        frame = materialize(inp)
        weather = materialize(inp["weather"]) if "weather" in inp else None
        before = frame.copy(deep=True)
        weather_before = weather.copy(deep=True) if weather is not None else None
        with (out / (name + ".input-before.pickle")).open("xb") as stream:
            pickle.dump((before, weather_before), stream, protocol=5)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            actual = sdk.evaluate_zone_comfort(
                request["ruleId"],
                frame,
                binding=binding["binding"],
                params_by_rule={request["ruleId"]: inp["parameters"]},
                weather_frame=weather,
                weather_binding=binding.get("weatherBinding"),
                equipment_id="ZONE-1",
                equipment_kind=inp["equipmentKind"],
                equipment_type=inp["equipmentType"],
                poll_seconds=inp["pollSeconds"],
                apply_quality=inp["applyQuality"],
            )
        # Raw result is saved before comparison or normalization.
        with (out / (name + ".actual.pickle")).open("xb") as stream:
            pickle.dump(dict(actual=actual, warnings=list(caught)), stream, protocol=5)
        with (out / (name + ".input-after.pickle")).open("xb") as stream:
            pickle.dump((frame, weather), stream, protocol=5)
        primitive = typed(actual)
        save(out / (name + ".actual.json"), primitive)
        pd.testing.assert_frame_equal(frame, before, check_exact=True)
        if weather is not None:
            pd.testing.assert_frame_equal(weather, weather_before, check_exact=True)
        compare(actual, expected, frame.index)
        assert not caught, "Unexpected scientific warning"
        row = dict(
            ruleId=case["ruleId"],
            caseId=name,
            level=2,
            **{"pass": True},
            differences=[],
            implementationVersion=sdk.__version__,
            runtimeVersion="Python"
            + platform.python_version()
            + ";"
            + ";".join(
                n + "=" + importlib.metadata.version(n)
                for n in ("pandas", "numpy", "python-dateutil")
            ),
        )
        rows.append(row)
        outcomes.append(
            dict(
                ruleId=case["ruleId"],
                caseId=name,
                actualSHA256=hashlib.sha256(
                    (out / (name + ".actual.json")).read_bytes()
                ).hexdigest(),
                complete19Fields=len(actual),
                inputUnchanged=True,
                warnings=[],
            )
        )
    inventory = {}
    for path in sorted(target.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
            inventory[path.relative_to(target).as_posix()] = hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
    save(out / "installed-files.json", inventory)
    assert hashlib.sha256(Path(__file__).read_bytes()).hexdigest() == capture_sha
    assert hashlib.sha256(comparison_path.read_bytes()).hexdigest() == comparison_sha
    save(
        out / "receipt.json",
        dict(
            results=rows,
            outcomes=outcomes,
            sdkOrigin=str(sdk.__file__),
            zoneOrigin=str(installed.__file__),
            python=sys.version,
            platform=platform.platform(),
            machine=platform.machine(),
            captureSourceSHA256=capture_sha,
            comparisonSourceSHA256=comparison_sha,
        ),
    )
    print(f"Installed {target.name}: {len(rows)} complete typed19 cases pass")


if __name__ == "__main__":
    main()
