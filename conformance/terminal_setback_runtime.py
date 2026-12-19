"""Installed public API producer; each opaque actual precedes publication/comparison."""

import importlib.metadata
import json
import os
from pathlib import Path
import pickle
import platform
import sys
import traceback
import warnings
from typing import Any, Callable


def durable(path, body):
    with path.open("xb") as stream:
        stream.write(body)
        stream.flush()
        os.fsync(stream.fileno())


def save(path, value):
    durable(path, (json.dumps(value, indent=2) + "\n").encode())


def observe(directory, name, primitive, call: Callable[[], Any]) -> Any:
    save(directory / (name + ".arguments.json"), primitive)
    actual: Any
    error: BaseException | None
    actual = error = None
    with warnings.catch_warnings(record=True) as recorded:
        warnings.simplefilter("always")
        try:
            actual = call()
        except BaseException as caught:
            error = caught
        durable(
            directory / (name + ".pickle"),
            pickle.dumps(dict(actual=actual, error=error, warnings=list(recorded)), protocol=5),
        )
        # All type/message formatting and projection follows durable raw custody.
        save(
            directory / (name + ".error-warnings.json"),
            dict(
                error=None
                if error is None
                else dict(
                    actualClass=type(error).__module__ + "." + type(error).__qualname__,
                    message=str(error),
                    frames=traceback.format_tb(error.__traceback__),
                ),
                warnings=[
                    dict(
                        category=w.category.__module__ + "." + w.category.__qualname__,
                        message=str(w.message),
                        filename=w.filename,
                        lineno=w.lineno,
                    )
                    for w in recorded
                ],
            ),
        )
    if error is not None:
        raise error
    if recorded:
        raise AssertionError("Unexpected warning in bounded Source15 zero-warning campaign")
    return actual


def execute(root, manifest, out):
    out = Path(out)
    out.mkdir(exist_ok=False, parents=True)
    bindings: dict[str, Any] = {}

    def load_modules():
        import numpy as np
        import pandas as pd
        import open_building_analytics.terminal_setback as installed
        from open_building_analytics.terminal_setback import evaluate_terminal_setback, preflight
        from open_building_analytics import __version__
        from conformance.terminal_setback import checked, checked_bytes, MODULE
        from conformance.terminal_setback_compare import compare
        from conformance.terminal_setback_typed import result, index, tree, type_name

        bindings.update(
            np=np,
            pd=pd,
            installed=installed,
            evaluate_terminal_setback=evaluate_terminal_setback,
            preflight=preflight,
            __version__=__version__,
            checked=checked,
            checked_bytes=checked_bytes,
            MODULE=MODULE,
            compare=compare,
            result=result,
            index=index,
            tree=tree,
            type_name=type_name,
        )

    observe(
        out,
        "imports",
        dict(
            namespaces=[
                "numpy",
                "pandas",
                "open_building_analytics.terminal_setback",
                "conformance.terminal_setback",
                "conformance.terminal_setback_compare",
                "conformance.terminal_setback_typed",
            ],
            scope="raw-captured native qualification context; no evaluator call",
        ),
        load_modules,
    )
    np, pd, installed = (bindings[key] for key in ("np", "pd", "installed"))
    evaluate_terminal_setback = bindings["evaluate_terminal_setback"]
    preflight, version = bindings["preflight"], bindings["__version__"]
    checked, checked_bytes = bindings["checked"], bindings["checked_bytes"]
    module, compare = bindings["MODULE"], bindings["compare"]
    result, index, tree, type_name = (
        bindings[key] for key in ("result", "index", "tree", "type_name")
    )
    save(
        out / "runtime.json",
        dict(
            python=sys.version,
            executable=sys.executable,
            implementationVersion=version,
            modulePath=str(installed.__file__),
            integerPolicy=sys.get_int_max_str_digits(),
            pandasPath=str(pd.__file__),
            numpyPath=str(np.__file__),
            numpyErrorPolicy=np.geterr(),
            pandasOptions={
                key: pd.get_option(key)
                for key in ("compute.use_bottleneck", "compute.use_numexpr", "compute.use_numba")
            },
            dependencyVersions={
                name: importlib.metadata.version(name)
                for name in ("pandas", "numpy", "python-dateutil")
            },
            warningObserver="explicit always within restored catch_warnings context",
        ),
    )
    results, diagnostics = [], []
    for case in manifest["cases"]:
        name = case["caseId"]
        if type(name) is not str or Path(name).name != name or name in ("", ".", ".."):
            raise ValueError("Unsafe case output name")
        directory = out / name
        directory.mkdir()
        request_raw = checked_bytes(root, case["request"])
        durable(directory / "request-raw.json", request_raw)
        request = observe(
            directory,
            "request-parse",
            dict(reference=case["request"], raw="request-raw.json"),
            lambda: json.loads(request_raw),
        )
        save(directory / "request.json", request)
        observe(
            directory,
            "preflight",
            dict(ruleId=request["ruleId"]),
            lambda: preflight(request["ruleId"]),
        )
        actual_contract = Path(installed.__file__).parent / "source/_generated/contract.json"
        source_contract = root / module / "source/_generated/contract.json"
        if actual_contract.read_bytes() != source_contract.read_bytes():
            raise ValueError("Installed terminal setback artifact differs from report source")
        clock = request["clock"]
        idx = observe(
            directory,
            "index",
            clock,
            lambda: pd.DatetimeIndex(
                np.asarray(clock["ticks"], dtype="int64").view("datetime64[" + clock["unit"] + "]"),
                tz=clock["timezone"],
            ),
        )
        frame = observe(
            directory,
            "frame",
            dict(
                columns=request["columns"],
                columnDtypes=request["columnDtypes"],
                attributes=request["attributes"],
            ),
            lambda: pd.DataFrame(
                {
                    key: pd.Series(values, index=idx, dtype=request["columnDtypes"][key])
                    for key, values in request["columns"].items()
                }
            ),
        )
        frame.attrs.update(request["attributes"])
        durable(directory / "frame-with-attributes.pickle", pickle.dumps(frame, protocol=5))
        save(
            directory / "frame-metadata.json",
            dict(
                index=index(frame.index, pd, np),
                dtypes={key: str(value) for key, value in frame.dtypes.items()},
                attributes=tree(frame.attrs, pd, np),
            ),
        )
        scope, context = request["scope"], request["context"]
        kwargs = dict(
            equipment_id=scope["equipmentId"],
            equipment_kind=scope["equipmentKind"],
            equipment_type=scope["equipmentType"],
            poll_seconds=request["pollSeconds"],
            params_by_rule={"VAV-2": request["sourceParameters"]},
            weather=None,
            require_operational_gates=context["requireOperationalGates"],
            apply_quality=context["applyQuality"],
            skip_weather_merge=context["skipWeatherMerge"],
        )
        actual = observe(
            directory,
            "public-call",
            dict(
                ruleId=request["ruleId"],
                configuration=kwargs,
                frame="durable frame-with-attributes.pickle",
            ),
            lambda: evaluate_terminal_setback(request["ruleId"], frame, **kwargs),
        )
        actual_class = type_name(actual)
        save(directory / "actual-class.json", dict(actualClass=actual_class))
        body = observe(
            directory, "publication", dict(owner="actual native to_dict"), lambda: actual.to_dict()
        )
        projection = observe(
            directory,
            "projection",
            dict(owner="typed raw-first observer"),
            lambda: result(actual, body, request, pd, np),
        )
        save(directory / "projection.json", projection)
        # Expected values are not loaded until all actual observations are durable.
        expected = checked(root, case["expected"])
        compare(projection, expected, actual_class)
        row = dict(
            ruleId=case["ruleId"],
            caseId=name,
            level=2,
            **{"pass": True},
            differences=[],
            implementationVersion=version,
            runtimeVersion="Python"
            + platform.python_version()
            + ";"
            + ";".join(key + "=" + importlib.metadata.version(key) for key in ("pandas", "numpy")),
        )
        save(directory / "comparison.json", row)
        results.append(row)
        diagnostics.append(
            dict(
                ruleId=case["ruleId"],
                caseId=name,
                actualClass=actual_class,
                rawDirectory=str(directory),
                scope="bounded Source15, no full-domain parity",
            )
        )
    return results, diagnostics
