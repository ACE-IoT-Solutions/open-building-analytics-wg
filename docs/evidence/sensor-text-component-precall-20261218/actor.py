"""HELD exact text-owner components only; never import the SDK or scientific packages."""

import argparse
import hashlib
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import pickle
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
HELD = {"datetime-huge-tick-parse-before-bound", "tag-leading-zero"}


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--go", required=True)
    parser.add_argument("--plan-sha256", required=True)
    args = parser.parse_args()
    assert args.go == "ROOT_REVIEWED_TEXT_COMPONENT_9_PLUS_2_ONLY"
    plan_raw = (HERE / "_generated/plan.json").read_bytes()
    assert hashlib.sha256(plan_raw).hexdigest() == args.plan_sha256
    plan = json.loads(plan_raw)
    out = Path(plan["output"])
    out.mkdir(exist_ok=False)
    environment = {
        "expectedValues": {key: os.environ.get(key) for key in plan["environment"]},
        "extraKeys": {
            key: {
                "bytes": len(value.encode()),
                "sha256": hashlib.sha256(value.encode()).hexdigest(),
            }
            for key, value in os.environ.items()
            if key not in plan["environment"]
        },
        "executable": sys.executable,
        "flags": repr(sys.flags),
        "version": sys.version,
        "integerLimit": sys.get_int_max_str_digits(),
        "recursionLimit": sys.getrecursionlimit(),
    }
    (out / "startup-first.json").write_text(json.dumps(environment, indent=2) + "\n")
    assert all(os.environ.get(key) == value for key, value in plan["environment"].items())
    assert set(environment["extraKeys"]) <= {"LC_CTYPE", "__CF_USER_TEXT_ENCODING"}
    if "LC_CTYPE" in environment["extraKeys"]:
        assert os.environ["LC_CTYPE"] == "UTF-8"
    if "__CF_USER_TEXT_ENCODING" in environment["extraKeys"]:
        assert environment["extraKeys"]["__CF_USER_TEXT_ENCODING"] == {
            "bytes": 13,
            "sha256": "bfea86ae0b123713ac5b1af20b2dd4ead4f0bb81822ed654e80347e6fa420f3b",
        }
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization == 0
    assert environment["integerLimit"] == plan["integerLimit"]
    for name, expected in plan["inputs"].items():
        assert pin(Path(name)) == expected
    documents = [json.loads(Path(name).read_bytes()) for name in plan["controls"]]
    controls = [row for document in documents for row in document["cases"]]
    assert [row["id"] for row in controls] == [row["id"] for row in plan["partition"]]
    audit_events, setter_attempts = [], []

    def audit(event, values):
        if event == "import":
            name = str(values[0])
            audit_events.append(name)
            assert not name.startswith(("numpy", "pandas", "open_fdd", "open_building_analytics"))
        assert not event.startswith(("socket.", "subprocess.", "os.system"))

    def profile(frame, event, value):
        if event == "c_call" and (
            value is sys.set_int_max_str_digits or value is sys.setrecursionlimit
        ):
            setter_attempts.append(getattr(value, "__name__", "unknown"))
            raise AssertionError("Global resource setter forbidden")

    def load_component(name):
        path = Path(plan["components"][name])
        assert pin(path) == plan["inputs"][str(path)]
        spec = importlib.util.spec_from_file_location("_owned_sensor_text_component." + name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module

    sys.addaudithook(audit)
    package = types.ModuleType("_owned_sensor_text_component")
    package.__path__ = [str(Path(plan["components"]["text"]).parent)]
    package.__spec__ = importlib.machinery.ModuleSpec(
        package.__name__, loader=None, is_package=True
    )
    sys.modules[package.__name__] = package
    sys.setprofile(profile)
    complete = False
    try:
        integers = load_component("integers")
        text = load_component("text")

        def materialize(value):
            if type(value) is dict:
                if value.get("kind") == "integer" and set(value) == {"kind", "decimal"}:
                    return integers.parse_integer(value["decimal"])
                if value.get("kind") == "decimal" and set(value) == {"kind", "lexeme"}:
                    return float(value["lexeme"])
                return {key: materialize(item) for key, item in value.items()}
            if type(value) is list:
                return [materialize(item) for item in value]
            return value

        completed = []
        for ordinal, (control, scope) in enumerate(zip(controls, plan["partition"], strict=True)):
            selected = out / f"{ordinal:02d}-{control['id']}"
            selected.mkdir()
            (selected / "input-original.json").write_text(json.dumps(control, indent=2) + "\n")
            if control["id"] in HELD:
                (selected / "held.json").write_text(
                    json.dumps({"scope": scope["scope"], "nativeCalls": 0}) + "\n"
                )
                continue
            try:
                value = materialize(control["value"])
                (selected / "input-actual.pickle").write_bytes(pickle.dumps(value, protocol=5))
                if scope["scope"] == "ACTUAL_TEXT_OWNER":
                    name = "source_text" if "expectedText" in control else "source_repr"
                    actual = getattr(text, name)(value)
                    expected = control.get("expectedText", control.get("expectedRepr"))
                else:
                    representation = text.source_repr(value)
                    actual = (
                        control["name"] + " must be a finite number, got " + representation
                        if control["id"] == "finite-wrong-list"
                        else "sensor limits: invalid series id " + representation
                    )
                    expected = control["expectedMessage"]
                # Save original opaque return BEFORE type or expected comparison.
                (selected / "return-actual.pickle").write_bytes(pickle.dumps(actual, protocol=5))
                (selected / "actual-first.json").write_text(
                    json.dumps(
                        {
                            "scope": scope["scope"],
                            "type": type(actual).__module__ + "." + type(actual).__name__,
                            "value": actual,
                            "validatorExecuted": False,
                        },
                        indent=2,
                    )
                    + "\n"
                )
            except BaseException as error:
                (selected / "exception-actual.pickle").write_bytes(pickle.dumps(error, protocol=5))
                (selected / "exception-first.json").write_text(
                    json.dumps(
                        {
                            "type": type(error).__module__ + "." + type(error).__name__,
                            "frames": [
                                dict(file=f.filename, line=f.lineno, function=f.name)
                                for f in traceback.extract_tb(error.__traceback__)
                            ],
                        },
                        indent=2,
                    )
                    + "\n"
                )
                raise
            assert type(actual) is str and actual == expected
            completed.append({"id": control["id"], "scope": scope["scope"], "exactSpelling": True})
            (out / "progress.json").write_text(json.dumps(completed, indent=2) + "\n")
        assert len(completed) == 11
        complete = True
    finally:
        sys.setprofile(None)
        after = {name: pin(Path(name)) for name in plan["inputs"]}
        final = {
            "integerLimit": sys.get_int_max_str_digits(),
            "recursionLimit": sys.getrecursionlimit(),
            "setterAttempts": setter_attempts,
            "importAudit": audit_events,
            "sysPath": sys.path,
            "componentOrigins": {
                name: str(getattr(module, "__file__", ""))
                for name, module in sys.modules.items()
                if name.startswith("_owned_sensor_text_component")
            },
            "inputPins": after,
            "complete": complete,
        }
        (out / "post-custody-first.json").write_text(json.dumps(final, indent=2) + "\n")
    assert after == plan["inputs"] and not setter_attempts
    assert (
        final["integerLimit"] == environment["integerLimit"]
        and final["recursionLimit"] == environment["recursionLimit"]
    )
    assert not any(
        name.startswith(("numpy", "pandas", "open_fdd", "open_building_analytics"))
        for name in sys.modules
    )
    (out / "complete.json").write_text(
        json.dumps(
            {
                "textControls": 9,
                "auxiliarySpellingCompositions": 2,
                "carrierClockRecordsHeld": 2,
                "validatorBehaviorQualified": False,
                "depthParityQualified": False,
                "scientificCalls": 0,
                "globalSetters": 0,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
