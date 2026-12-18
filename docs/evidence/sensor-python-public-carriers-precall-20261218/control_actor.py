"""Unexecuted fixed static/mixed controls and separately labeled atomic batches."""

import argparse
import hashlib
from importlib import import_module
import json
from pathlib import Path
import pickle
import sys
import traceback

CONTROL_SHA = "1af97dbf978caaf2163602d5241c82cc7b162b5457470844764dc62d7fe90573"


def main():
    parser = argparse.ArgumentParser()
    for name in ["site", "dependencies", "controls", "comparison", "out"]:
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--phase", choices=["static", "atomic"], required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    helpers = import_module("public_actor")
    ledger, pin = helpers.ledger, helpers.pin
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization == 0
    assert hashlib.sha256(args.controls.read_bytes()).hexdigest() == CONTROL_SHA
    rows = json.loads(args.controls.read_bytes())["cases"]
    frozen = []
    for row in rows:
        values = {}
        for key in ["payload", "configuration", "expected"]:
            if key in row:
                entry = row[key]
                path = Path(entry["path"])
                assert pin(path) == {name: entry[name] for name in ["bytes", "sha256"]}
                values[key] = path.read_bytes()
        frozen.append((row, values))
    sys.path.insert(0, str(args.comparison.parent))
    compare = import_module(args.comparison.stem).compare
    package = args.site.resolve() / "open_building_analytics"
    before, deps_before = ledger(package), ledger(args.dependencies)
    (args.out / "package-before.json").write_text(json.dumps(before, indent=2) + "\n")
    (args.out / "dependencies-before.json").write_text(json.dumps(deps_before, indent=2) + "\n")
    sys.path[:0] = [str(args.site.resolve()), str(args.dependencies.resolve())]
    events = []

    def audit(event, details):
        if event == "import":
            name = str(details[0])
            events.append(name)
            if name.startswith(("open_fdd", "open_building_analytics.legacy")):
                raise AssertionError("No upstream or legacy detector import")
        if event.startswith(("socket.", "subprocess.", "os.system")):
            raise AssertionError("No network or subprocess in public control actor")

    sys.addaudithook(audit)
    api = import_module("open_building_analytics.sensor_sweeps.public")
    assert Path(api.__file__).resolve().parent == package / "sensor_sweeps"
    touches, frames = [], []

    class Poison:
        def fail(self, *_):
            touches.append("CALLER_TOUCHED")
            raise AssertionError("CSV payload accessed before static configuration refusal")

        __str__ = __bytes__ = __iter__ = __getitem__ = __fspath__ = __eq__ = __bool__ = __len__ = (
            fail
        )

    def profile(frame, event, _arg):
        if (
            event == "call"
            and frame.f_globals.get("__name__") == "open_building_analytics.sensor_sweeps.engine"
            and frame.f_code.co_name == "evaluate_frame"
        ):
            frames.append(frame.f_locals["spec"]["equipmentId"])

    count = 0
    sys.setprofile(profile)
    try:
        with (args.out / "actual-first.jsonl").open("x") as output:
            for row, values in frozen:
                if (row["detectorFramesExpected"] == 0) != (args.phase == "static"):
                    continue
                touches.clear()
                frames.clear()
                selected = args.out / row["id"]
                selected.mkdir(parents=True, exist_ok=False)
                payload = values.get("payload")
                if row["payloadPoison"]:
                    payload = Poison()
                elif row.get("payloadSpecial") == "lone-surrogate-text":
                    payload = "\ud800"
                try:
                    if row["route"] == "json":
                        actual = api.evaluate_sensor_sweep_json(
                            row["ruleId"], row["profileId"], payload
                        )
                    else:
                        actual = api.evaluate_sensor_sweep_csv(
                            row["ruleId"], row["profileId"], payload, values["configuration"]
                        )
                except Exception as error:
                    (selected / "unexpected-exception.json").write_text(
                        json.dumps(
                            {
                                "type": type(error).__module__ + "." + type(error).__qualname__,
                                "message": str(error),
                                "traceback": traceback.format_exc(),
                            },
                            indent=2,
                        )
                        + "\n"
                    )
                    raise
                (selected / "native-return.pickle").write_bytes(pickle.dumps(actual, protocol=5))
                record = {
                    "id": row["id"],
                    "actual": actual,
                    "touches": list(touches),
                    "detectorFrames": list(frames),
                }
                (selected / "actual.json").write_text(json.dumps(record, indent=2) + "\n")
                output.write(json.dumps(record) + "\n")
                output.flush()
                expected = json.loads(values["expected"])
                checked = actual
                if row["comparisonPolicy"].startswith("Exact error keys/code/path"):
                    assert set(actual) == {"profileId", "policyId", "error"}
                    assert set(actual["error"]) == {"code", "path", "message"}
                    assert type(actual["error"]["message"]) is str and actual["error"]["message"]
                    checked = {
                        **actual,
                        "error": {k: v for k, v in actual["error"].items() if k != "message"},
                    }
                issues = compare(checked, expected, hand_hours=args.phase == "atomic")
                (selected / "comparison.json").write_text(json.dumps({"issues": issues}) + "\n")
                assert not issues, (row["id"], issues)
                assert not touches and len(frames) == row["detectorFramesExpected"], row["id"]
                if args.phase == "atomic" and "sourceRefusal" in actual:
                    assert "results" not in actual
                count += 1
                (args.out / "progress.json").write_text(json.dumps({"passed": count}) + "\n")
    finally:
        sys.setprofile(None)
        after, deps_after = ledger(package), ledger(args.dependencies)
        (args.out / "package-after.json").write_text(json.dumps(after, indent=2) + "\n")
        (args.out / "dependencies-after.json").write_text(json.dumps(deps_after, indent=2) + "\n")
        (args.out / "post.json").write_text(
            json.dumps(
                {
                    "packageZeroDrift": before == after,
                    "dependenciesZeroDrift": deps_before == deps_after,
                }
            )
            + "\n"
        )
    assert before == after and deps_before == deps_after
    assert count == (128 if args.phase == "static" else 4)
    (args.out / "complete.json").write_text(
        json.dumps(
            {
                "passed": count,
                "phase": args.phase,
                "callerTouches": 0,
                "canonicalAdmission": False,
                "widerClockQualification": False,
                "imports": events,
            }
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
