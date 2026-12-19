"""Unexecuted metadata-only actor for an owned noneditable-package clone."""

import argparse
import hashlib
from importlib import import_module
import importlib.util
import json
from pathlib import Path
import sys
import traceback

CONTROLS_SHA = "e825e4e740fa98df3fb89bed752d006438bf74b6933ee46d03bd7f8b2c117c45"


def ledger(root):
    return {
        str(p.relative_to(root)): dict(
            sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
            mode=p.stat().st_mode,
            symlink=p.is_symlink(),
        )
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", type=Path, required=True)
    parser.add_argument("--dependencies", type=Path, required=True)
    parser.add_argument("--proposal", type=Path, required=True)
    parser.add_argument("--controls", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--fixture", choices=["registered-positive", "unregistered-default"], required=True
    )
    args = parser.parse_args()
    site = args.site.resolve()
    package = site / "open_building_analytics"
    assert site.is_relative_to(Path("/tmp").resolve())
    if args.fixture == "registered-positive":
        marker = json.loads((site / "OWNED-DISPOSABLE-METADATA-CLONE.json").read_bytes())
        assert marker == {
            "owner": "sensor-python-gate-metadata-controls",
            "immutableOriginal": False,
        }
    else:
        # Read-only default controls use no physical mutation or clone marker.
        assert all(
            row["variant"] == "unregistered-default"
            for row in json.loads(args.controls.read_bytes())["cases"]
            if row["fixture"] == args.fixture
        )
    assert hashlib.sha256(args.controls.read_bytes()).hexdigest() == CONTROLS_SHA
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization == 0
    args.out.mkdir(exist_ok=False)
    helper = Path(__file__).resolve().with_name("gate_variants.py")

    spec = importlib.util.spec_from_file_location("owned_physical_variants", helper)
    variants = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(variants)
    sys.path[:0] = [str(site), str(args.dependencies.resolve())]
    public = import_module("open_building_analytics.sensor_sweeps.public")
    assert Path(public.__file__).resolve().parent == package / "sensor_sweeps"
    assert "open_building_analytics.sensor_sweeps.engine" not in sys.modules
    before = ledger(package)
    (args.out / "package-before.json").write_text(json.dumps(before, indent=2) + "\n")
    touches = []

    class Poison:
        def fail(self, *_):
            touches.append("CALLER_TOUCHED")
            raise AssertionError("Caller touched during metadata preflight")

        __str__ = __bytes__ = __iter__ = __getitem__ = __fspath__ = __eq__ = __bool__ = __len__ = (
            fail
        )

    counter = []

    def profile(frame, event, _arg):
        if (
            event == "call"
            and frame.f_globals.get("__name__", "").startswith(
                "open_building_analytics.sensor_sweeps."
            )
            and frame.f_code.co_name in {"evaluate_request", "evaluate_frame", "masks", "intervals"}
        ):
            counter.append(frame.f_code.co_name)
            raise AssertionError("Detector entered during metadata-only controls")

    sys.setprofile(profile)
    count = 0
    try:
        with (args.out / "actual-first.jsonl").open("x") as output:
            for row in json.loads(args.controls.read_bytes())["cases"]:
                if row["fixture"] != args.fixture:
                    continue
                rule = row.get("ruleId", "openfdd.sv-range")
                selected = rule
                if row["variant"] == "unknown-selector":
                    selected = {
                        "unknown-string": "openfdd.unknown",
                        "none": None,
                        "boolean": False,
                        "array": [],
                        "object": {},
                        "poison": Poison(),
                    }[row["selectorKind"]]
                with variants.mutation(package, args.proposal, rule, row["variant"]):
                    try:
                        if row["api"] == "json":
                            actual = public.evaluate_sensor_sweep_json(selected, Poison(), Poison())
                        else:
                            actual = public.evaluate_sensor_sweep_csv(
                                selected, Poison(), Poison(), Poison()
                            )
                    except Exception as error:
                        output.write(
                            json.dumps(
                                dict(
                                    id=row["id"],
                                    unexpectedHostException=dict(
                                        type=type(error).__module__
                                        + "."
                                        + type(error).__qualname__,
                                        message=str(error),
                                        traceback=traceback.format_exc(),
                                    ),
                                )
                            )
                            + "\n"
                        )
                        output.flush()
                        raise
                    record = dict(
                        id=row["id"],
                        actual=actual,
                        touches=list(touches),
                        detectorCalls=list(counter),
                        sensorEngineImported="open_building_analytics.sensor_sweeps.engine"
                        in sys.modules,
                    )
                    output.write(json.dumps(record) + "\n")
                    output.flush()
                    assert actual == {
                        "profileId": None,
                        "policyId": "openfdd-sensor-sweeps-16b34032-pandas-product-v1",
                        "error": row["expected"],
                    }, row["id"]
                    assert not touches and not counter and not record["sensorEngineImported"], row[
                        "id"
                    ]
                assert ledger(package) == before, row["id"]
                count += 1
    finally:
        sys.setprofile(None)
        (args.out / "package-after.json").write_text(json.dumps(ledger(package), indent=2) + "\n")
        (args.out / "progress.json").write_text(
            json.dumps(dict(completed=count, touches=touches, detectorCalls=counter), indent=2)
            + "\n"
        )
    assert ledger(package) == before
    (args.out / "complete.json").write_text(
        json.dumps(
            dict(
                controls=count,
                physicalRestorationExact=True,
                detectorCalls=0,
                touches=0,
                scientificOrInstalledQualificationClaim=False,
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
