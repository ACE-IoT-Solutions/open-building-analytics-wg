"""UNEXECUTED real installed CLI observer; no evaluator replacement or replay."""

import argparse
import hashlib
import json
from pathlib import Path
import pickle
import runpy
import sys
import traceback


HERE = Path(__file__).parent
CALLERS = {
    "conformance.profile_runner",
    "conformance.minimum_oa",
    "conformance.chilled_water",
    "conformance.condenser_water",
}
COMPARATORS = {
    "conformance.unitary_fcu",
    "conformance.unitary_fcu_scoped",
    "conformance.schedule_runtime",
    "conformance.reset_trim",
    "conformance.vpacc",
    "conformance.aircx",
    "conformance.economizer",
    "conformance.minimum_oa",
    "conformance.chilled_water",
    "conformance.condenser_water_protocol",
    "open_building_analytics.source_screening.comparison",
}


class FirstMismatch(BaseException):
    pass


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def identity(frame):
    values = frame.f_locals
    card = values.get("card", {})
    rule = values.get("rule_id", values.get("rule", card.get("id", frame.f_globals.get("RULE"))))
    for name in ["literal", "case", "row"]:
        value = values.get(name)
        if isinstance(value, dict):
            case = value.get("id", value.get("case_id", value.get("caseId")))
            if case is not None:
                return rule, case
    raise RuntimeError("Cannot identify actual CLI comparison context")


def is_caller(frame):
    if frame is None:
        return False
    module = frame.f_globals.get("__name__")
    return (module == "__main__" and frame.f_code.co_name == "main") or (
        module in CALLERS and frame.f_code.co_name == "run"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--selector", choices=["normal", "szvav", "oa1", "chw1", "cw3"], required=True
    )
    parser.add_argument("--go", required=True)
    args = parser.parse_args()
    assert args.go == "ROOT_REVIEWED_CURRENT_ROOT_CONSUMER"
    plan = json.loads((HERE / "_generated/plan.json").read_bytes())
    target = Path(plan["target"])
    context = target / "context"
    site = context / ".installed/wheel"
    output = target / ("actual-" + args.selector + "-first")
    output.mkdir(exist_ok=False)
    expected = plan["consumers"][args.selector]
    required = expected["membership"]
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization == 0
    sys.path[:0] = [str(site), str(target / "dependencies"), str(context)]
    records = (output / "actual-first.jsonl").open("x")
    exceptions = (output / "exception-events-first.jsonl").open("x")
    pending = {}
    count = 0

    def profile(frame, event, value):
        nonlocal count
        module = frame.f_globals.get("__name__", "")
        function = frame.f_code.co_name
        comparator = (module in COMPARATORS or module == "__main__") and function in {
            "compare",
            "differences",
            "compare_five_fields",
        }
        if event == "call" and comparator and is_caller(frame.f_back):
            actual = frame.f_locals["actual"]
            wanted = frame.f_locals.get("expected", frame.f_locals.get("case"))
            rule, case = identity(frame.f_back)
            assert count < len(required) and {"ruleId": rule, "caseId": case} == required[count]
            selected = output / f"{count:04d}"
            selected.mkdir()
            # The opaque native object is retained BEFORE JSON or comparison.
            (selected / "actual-native.pickle").write_bytes(pickle.dumps(actual, protocol=5))
            (selected / "actual.json").write_text(json.dumps(actual, allow_nan=False) + "\n")
            (selected / "comparison-input.json").write_text(
                json.dumps(wanted, allow_nan=False) + "\n"
            )
            record = {
                "ordinal": count,
                "ruleId": rule,
                "caseId": case,
                "comparisonModule": module,
                "comparisonFunction": function,
                "actual": actual,
                "actualFile": str(selected / "actual.json"),
            }
            records.write(json.dumps(record, allow_nan=False) + "\n")
            records.flush()
            pending[id(frame)] = (selected, record)
        elif event == "return" and id(frame) in pending:
            selected, record = pending.pop(id(frame))
            prior = frame.f_back.f_locals.get("errors", []) if frame.f_back is not None else []
            observed = {"returnedDifferences": value, "priorRunnerErrors": prior}
            (selected / "comparison-return.json").write_text(json.dumps(observed) + "\n")
            if not isinstance(value, list) or value or prior:
                raise FirstMismatch(f"{record['ruleId']}/{record['caseId']}: {observed!r}")
            count += 1
            (output / "progress.json").write_text(json.dumps({"compared": count}) + "\n")
        elif event == "call" and module == "__main__" and function == "result_record":
            if frame.f_locals["errors"]:
                failure = {key: frame.f_locals[key] for key in ["rule_id", "case_id", "errors"]}
                (output / "first-result-record-failure.json").write_text(json.dumps(failure) + "\n")
                raise FirstMismatch(str(failure))

    def trace(frame, event, value):
        module = frame.f_globals.get("__name__", "")
        if event == "call":
            if module.startswith("open_building_analytics") and frame.f_code.co_name in {
                "evaluate_exact",
                "evaluate_request",
                "evaluate_condition",
                "run",
            }:
                return trace
            return None
        if event == "exception":
            kind, error, tb = value
            # Actual exception event, not a fabricated final response. Runner semantics stay intact.
            record = {
                "module": module,
                "function": frame.f_code.co_name,
                "sourceType": kind.__module__ + "." + kind.__qualname__,
                "message": str(error),
                "traceback": "".join(traceback.format_exception(kind, error, tb)),
                "nativeFields": {
                    name: getattr(error, name)
                    for name in ["code", "path", "sqlstate"]
                    if hasattr(error, name)
                },
            }
            exceptions.write(json.dumps(record) + "\n")
            exceptions.flush()
        return trace

    def audit(event, values):
        if event == "import":
            assert not str(values[0]).startswith("open_fdd")
        assert not event.startswith(("socket.", "subprocess.", "os.system"))

    sys.addaudithook(audit)
    sys.argv = [
        "open_building_analytics.conformance",
        "--out",
        str(output / "report.json"),
        "--diagnostics-out",
        str(output / "runner-diagnostics.json"),
    ]
    if args.selector != "normal":
        sys.argv += ["--profile", expected["profileId"]]
    sys.setprofile(profile)
    sys.settrace(trace)
    exit_code = 0
    try:
        runpy.run_module("open_building_analytics.conformance", run_name="__main__", alter_sys=True)
    except SystemExit as error:
        exit_code = error.code if isinstance(error.code, int) else 1
        if exit_code:
            raise
    finally:
        sys.setprofile(None)
        sys.settrace(None)
        records.close()
        exceptions.close()
        origins = {
            name: str(getattr(module, "__file__", ""))
            for name, module in sys.modules.items()
            if name.startswith("open_building_analytics")
        }
        (output / "sdk-origins.json").write_text(json.dumps(origins, indent=2) + "\n")
    assert not pending and count == len(required)
    assert all(Path(path).is_relative_to(site) for path in origins.values() if path)
    report = json.loads((output / "report.json").read_bytes())
    assert [
        {"ruleId": row["ruleId"], "caseId": row["caseId"]} for row in report["results"]
    ] == required
    assert all(row["pass"] and not row["differences"] for row in report["results"])
    (output / "complete.json").write_text(
        json.dumps(
            {
                "selector": args.selector,
                "cases": count,
                "actualCliExecutedOnce": True,
                "rawBeforeCompare": True,
                "evaluatorReplacement": False,
                "dependencyAdoption": False,
                "reportPromotion": False,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
