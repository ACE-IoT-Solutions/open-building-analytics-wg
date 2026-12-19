"""Unexecuted changed-duration106 observer; unchanged original complete expecteds."""

import argparse
import hashlib
from importlib import import_module
import json
from pathlib import Path
import pickle
import sys
import traceback

INPUT_SHA = "5a847f45fc6ea30effc7183b43b524c84d0a0bc20835fec2cdd3ab18865138a1"


def pin(path):
    body = path.read_bytes()
    return {"bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}


def authenticate(entry):
    path = Path(entry["path"])
    assert pin(path) == {key: entry[key] for key in ("bytes", "sha256")}, str(path)
    return path.read_bytes()


def ledger(base):
    result = {}
    for path in sorted(base.rglob("*")):
        assert not path.is_symlink(), str(path)
        if path.is_file():
            result[path.relative_to(base).as_posix()] = {
                **pin(path),
                "mode": path.stat().st_mode & 0o777,
            }
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", type=Path, required=True)
    parser.add_argument("--dependencies", type=Path, required=True)
    parser.add_argument("--dependency-manifest", type=Path, required=True)
    parser.add_argument("--dependency-manifest-sha256", required=True)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--selection", type=Path, required=True)
    parser.add_argument("--comparison", type=Path, required=True)
    parser.add_argument("--comparison-sha256", required=True)
    parser.add_argument("--hand-comparison-sha256", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--carrier", choices=["json-bytes", "csv-bytes"], required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization == 0 and not sys.flags.ignore_environment
    assert hashlib.sha256(args.inputs.read_bytes()).hexdigest() == INPUT_SHA
    frozen = []
    for row in json.loads(args.inputs.read_bytes())["cases"]:
        # Every unchanged request/expected and both CSV inputs authenticate
        # before any implementation import or public call, not just on demand.
        values = {key: authenticate(row[key]) for key in ("request", "expected")}
        csv = row["csv"]
        if set(csv) == {"input", "configuration", "independentRecoveredRequestExactKindsAndBits"}:
            assert csv["independentRecoveredRequestExactKindsAndBits"] is True
            values.update({key: authenticate(csv[key]) for key in ("input", "configuration")})
        else:
            assert row["id"] == "original44/empty-batch"
            assert csv == {
                "notRepresentable": "CSV contract requires one frame; empty batch remains JSON"
            }
        frozen.append((row, values))
    assert len(frozen) == 124 and sum("input" in values for _, values in frozen) == 123
    assert hashlib.sha256(args.selection.read_bytes()).hexdigest() == (
        "ab498b3db4aac487fec6788e28979386f91b8ae897016fc241cade7ee67ae457"
    )
    selection = json.loads(args.selection.read_bytes())
    assert selection["parentInputManifestSha256"] == INPUT_SHA
    lookup = {row["id"]: row for row, _ in frozen}
    assert len(selection["selected"]) == 106
    assert len({(row["route"], row["input"]["id"]) for row in selection["selected"]}) == 106
    assert all(row["input"] == lookup[row["input"]["id"]] for row in selection["selected"])
    selected_ids = [
        row["input"]["id"] for row in selection["selected"] if row["route"] == args.carrier
    ]
    assert len(selected_ids) == (102 if args.carrier == "json-bytes" else 4)
    frozen = [item for item in frozen if item[0]["id"] in selected_ids]
    assert [row["id"] for row, _ in frozen] == selected_ids
    assert hashlib.sha256(args.comparison.read_bytes()).hexdigest() == args.comparison_sha256
    hand = args.comparison.with_name("hand_compare.py")
    assert hashlib.sha256(hand.read_bytes()).hexdigest() == args.hand_comparison_sha256
    sys.path.insert(0, str(args.comparison.parent))
    compare = import_module(args.comparison.stem).compare
    package = args.site.resolve() / "open_building_analytics"
    before = ledger(package)
    deps_before = ledger(args.dependencies)
    assert (
        hashlib.sha256(args.dependency_manifest.read_bytes()).hexdigest()
        == args.dependency_manifest_sha256
    )
    assert deps_before == json.loads(args.dependency_manifest.read_bytes())
    (args.out / "package-before.json").write_text(json.dumps(before, indent=2) + "\n")
    (args.out / "dependencies-before.json").write_text(json.dumps(deps_before, indent=2) + "\n")
    (args.out / "runtime-before.json").write_text(
        json.dumps(
            {
                "executable": sys.executable,
                "version": sys.version,
                "executablePin": pin(Path(sys.executable)),
                "integerLimit": sys.get_int_max_str_digits(),
                "flags": repr(sys.flags),
            },
            indent=2,
        )
        + "\n"
    )
    sys.path[:0] = [str(args.site.resolve()), str(args.dependencies.resolve())]
    events = []

    def audit(event, details):
        if event == "import":
            name = str(details[0])
            events.append(name)
            if name.startswith(("open_fdd", "open_building_analytics.legacy")):
                raise AssertionError("No upstream or legacy detector import in public campaign")
        if event.startswith(("socket.", "subprocess.", "os.system")):
            raise AssertionError("No network or subprocess in public campaign")

    sys.addaudithook(audit)
    api = import_module("open_building_analytics.sensor_sweeps.public")
    assert Path(api.__file__).resolve().parent == package / "sensor_sweeps"
    count = 0
    try:
        with (args.out / "actual-first.jsonl").open("x") as output:
            for row, values in frozen:
                if args.carrier.startswith("csv") and "input" not in values:
                    continue
                selected = args.out / row["id"]
                selected.mkdir(parents=True, exist_ok=False)
                (selected / "request.json").write_bytes(values["request"])
                (selected / "expected.json").write_bytes(values["expected"])
                raw = values["request"] if args.carrier.startswith("json") else values["input"]
                config = values.get("configuration")
                if args.carrier.endswith("text"):
                    raw = raw.decode("utf-8")
                    config = config.decode("utf-8") if config is not None else None
                try:
                    if args.carrier.startswith("json"):
                        actual = api.evaluate_sensor_sweep_json(
                            row["ruleId"], row["profileId"], raw
                        )
                    else:
                        actual = api.evaluate_sensor_sweep_csv(
                            row["ruleId"], row["profileId"], raw, config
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
                # Preserve the actual owned return before serialization/projection
                # or comparisons can fail. These are trusted locally produced files.
                (selected / "native-return.pickle").write_bytes(pickle.dumps(actual, protocol=5))
                body = json.dumps(actual, ensure_ascii=True, allow_nan=False).encode("utf-8")
                (selected / "actual.json").write_bytes(body + b"\n")
                record = {"caseId": row["id"], "actual": actual, "carrier": args.carrier}
                output.write(json.dumps(record, allow_nan=False) + "\n")
                output.flush()
                # The opaque return above retains any parser-owned numeric
                # subclasses. The public contract compares its actual JSON
                # scalar kinds, without strengthening them to Python classes.
                issues = compare(
                    json.loads(body),
                    json.loads(values["expected"]),
                    hand_hours=row["id"].startswith("original44/"),
                )
                (selected / "comparison.json").write_text(json.dumps({"issues": issues}) + "\n")
                assert not issues, (row["id"], issues)
                count += 1
                (args.out / "progress.json").write_text(json.dumps({"passed": count}) + "\n")
    finally:
        package_after = ledger(package)
        dependencies_after = ledger(args.dependencies)
        (args.out / "package-after.json").write_text(json.dumps(package_after, indent=2) + "\n")
        (args.out / "dependencies-after.json").write_text(
            json.dumps(dependencies_after, indent=2) + "\n"
        )
        (args.out / "post.json").write_text(
            json.dumps(
                {
                    "packageZeroDrift": package_after == before,
                    "dependenciesZeroDrift": dependencies_after == deps_before,
                    "integerLimit": sys.get_int_max_str_digits(),
                }
            )
            + "\n"
        )
    assert ledger(package) == before
    assert ledger(args.dependencies) == deps_before
    (args.out / "complete.json").write_text(
        json.dumps(
            {
                "carrier": args.carrier,
                "passed": count,
                "publicCalls": count,
                "originalExpectedUnchanged": True,
                "packageMembersZeroDrift": len(before),
                "dependencyMembersZeroDrift": len(deps_before),
                "actualIntegerSetting": sys.get_int_max_str_digits(),
                "imports": events,
                "timezoneOrHugeIntegerDomainExpansionClaim": False,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
