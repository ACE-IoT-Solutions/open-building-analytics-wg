"""HELD namespace-origin metadata only; no evaluator or clock constructors."""

import argparse
import importlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
NAMES = [
    "open_building_analytics.rules",
    "open_building_analytics.rules.g36",
    "open_building_analytics.rules.g36.mzvav",
    "open_building_analytics.rules.oba",
    "open_building_analytics.rules.oba.sensor",
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--go", required=True)
    args = parser.parse_args()
    assert args.go == "ROOT_REVIEWED_NAMESPACE_IMPORT_METADATA_ONLY"
    plan = json.loads((HERE / "_generated/plan.json").read_bytes())
    out = Path(plan["namespaceOutput"])
    out.mkdir(exist_ok=False)
    site = Path(plan["context"]) / ".installed/wheel"
    sys.path.insert(0, str(HERE))
    from origin_observer import record_origins, validate_origins

    sys.path[:0] = [str(site), str(Path(plan["runtimeRoot"]) / "dependencies"), plan["context"]]
    audit_events = []

    def audit(event, values):
        if event == "import":
            audit_events.append({"event": event, "name": str(values[0])})
            assert not str(values[0]).startswith("open_fdd")
        assert not event.startswith(("socket.", "subprocess.", "os.system"))

    sys.addaudithook(audit)
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization == 0
    requested = ["open_building_analytics", *NAMES]
    blocked_calls = []

    def guard(frame, event, arg):
        if event == "call" and frame.f_globals.get("__name__", "").startswith(
            "open_building_analytics"
        ):
            name = frame.f_code.co_name
            if name == "run" or name.startswith("evaluate_"):
                blocked_calls.append({"module": frame.f_globals["__name__"], "function": name})
                (out / "blocked-evaluator-call.json").write_text(json.dumps(blocked_calls) + "\n")
                raise AssertionError("Evaluator calls forbidden in namespace metadata phase")

    sys.setprofile(guard)
    try:
        for name in requested:
            importlib.import_module(name)
    finally:
        sys.setprofile(None)

    actual = record_origins(sys.modules)
    (out / "actual-first.json").write_text(
        json.dumps(
            {
                "requestedImports": requested,
                "blockedEvaluatorCalls": blocked_calls,
                "origins": actual,
                "sysPath": sys.path,
                "flags": repr(sys.flags),
                "audit": audit_events,
            },
            indent=2,
        )
        + "\n"
    )
    validate_origins(actual, site)
    for name in NAMES:
        assert actual[name]["file"] is None
        assert actual[name]["specSearchLocations"] and actual[name]["packagePath"]
    (out / "complete.json").write_text(
        '{"scope":"SEPARATE_NAMESPACE_METADATA_ONLY","scientificCalls":0,"originalNormalMetadataBackfilled":false}\n'
    )


if __name__ == "__main__":
    main()
