"""Observer-only capture stages. No project imports, evaluator replacement or math."""

import json
from pathlib import Path
import pickle
import traceback


CALLERS = {
    "conformance.profile_runner",
    "conformance.minimum_oa",
    "conformance.chilled_water",
    "conformance.condenser_water",
}
COMPARATORS = {
    "conformance.unitary_fcu",
    "conformance.unitary_szvav",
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
PUBLIC = {
    ("open_building_analytics.engine", "run"),
    ("open_building_analytics.unitary_fcu.public", "evaluate_request"),
    ("open_building_analytics.unitary_szvav.public", "evaluate_request"),
    ("open_building_analytics.schedule_runtime.public", "evaluate_request"),
    ("open_building_analytics.reset_trim.public", "evaluate_request"),
    ("open_building_analytics.vpacc.public", "evaluate_request"),
    ("open_building_analytics.aircx", "evaluate_condition"),
    ("open_building_analytics.economizer_screening.public", "evaluate_exact"),
    ("open_building_analytics.source_screening.public", "evaluate_exact"),
    ("open_building_analytics.minimum_oa.public", "evaluate_exact"),
    ("open_building_analytics.chilled_water", "evaluate_exact"),
    ("open_building_analytics.condenser_water", "evaluate_exact"),
}


class FirstMismatch(BaseException):
    pass


def is_runner(frame):
    if frame is None:
        return False
    module = frame.f_globals.get("__name__")
    return (module == "__main__" and frame.f_code.co_name == "main") or (
        module in CALLERS and frame.f_code.co_name == "run"
    )


def runner(frame):
    while frame is not None and not is_runner(frame):
        frame = frame.f_back
    return frame


def identity(frame):
    values = frame.f_locals
    module = frame.f_globals.get("__name__")
    if module == "__main__" and frame.f_code.co_name == "main":
        card = values["card"]
        rule = card["id"]
        pipeline = card.get("pipeline", {})
        if rule in {f"g36.fcu.fc{i:02d}" for i in range(1, 6)} or "scheduleRuntime" in pipeline:
            case = values["literal"]["id"]
        elif "resetTrim" in pipeline:
            case = values["literal"]["case_id"]
        else:
            case = values["case"]["id"]
    elif module == "conformance.profile_runner":
        rule, case = values["rule_id"], values["case"]["id"]
    elif module in {"conformance.minimum_oa", "conformance.chilled_water"}:
        rule, case = frame.f_globals["RULE"], values["row"]["caseId"]
    elif module == "conformance.condenser_water":
        rule, case = values["rule"], values["case"]["caseId"]
    else:
        raise RuntimeError("Unknown actual runner identity route")
    if not isinstance(rule, str) or not isinstance(case, str):
        raise RuntimeError("Invalid actual runner identity fields")
    return {"ruleId": rule, "caseId": case}


class Observer:
    def __init__(self, output, required):
        self.output, self.required = Path(output), required
        self.count, self.sequence = 0, 0
        self.pending = {}
        self.records = (self.output / "actual-first.jsonl").open("x")
        self.stages = (self.output / "capture-stages-first.jsonl").open("x")
        self.exceptions = (self.output / "exception-events-first.jsonl").open("x")
        self.raw_cases = set()

    def capture(self, frame, value, stage):
        parent = runner(frame.f_back)
        if parent is None:
            return None
        selected = self.output / f"{self.count:04d}"
        selected.mkdir(exist_ok=True)
        filename = selected / f"{self.sequence:04d}-{stage}"
        self.sequence += 1
        # Persist the actual opaque object before instrumentation identity checks.
        filename.with_suffix(".pickle").write_bytes(pickle.dumps(value, protocol=5))
        (selected / (filename.name + "-unassigned.json")).write_text(
            json.dumps(
                {
                    "stage": stage,
                    "ordinal": self.count,
                    "opaqueFile": str(filename.with_suffix(".pickle")),
                    "scope": "RAW_CAPTURE_BEFORE_IDENTITY_OR_MEMBERSHIP",
                }
            )
            + "\n"
        )
        key = identity(parent)
        assert self.count < len(self.required) and key == self.required[self.count], key
        record = {
            **key,
            "stage": stage,
            "ordinal": self.count,
            "opaqueType": type(value).__module__ + "." + type(value).__qualname__,
            "module": frame.f_globals.get("__name__"),
            "function": frame.f_code.co_name,
            "opaqueFile": str(filename.with_suffix(".pickle")),
        }
        if isinstance(value, (dict, list, str, bool, int, float)) or value is None:
            filename.with_suffix(".json").write_text(json.dumps(value, allow_nan=False) + "\n")
            record["jsonFile"] = str(filename.with_suffix(".json"))
        self.stages.write(json.dumps(record) + "\n")
        self.stages.flush()
        self.raw_cases.add(self.count)
        return selected, key

    def profile(self, frame, event, value):
        module = frame.f_globals.get("__name__", "")
        function = frame.f_code.co_name
        parent = frame.f_back
        wrapper_parent = (
            parent is not None
            and parent.f_globals.get("__name__") in CALLERS
            and parent.f_code.co_name == "_python_evaluate"
        )
        native_return = (module, function) in PUBLIC and (is_runner(parent) or wrapper_parent)
        wrapper_return = module in CALLERS and function == "_python_evaluate" and is_runner(parent)
        projection_return = (
            module.startswith("open_building_analytics")
            and function == "as_dict"
            and is_runner(parent)
        )
        if event == "return" and (native_return or wrapper_return or projection_return):
            self.capture(
                frame,
                value,
                "native-return-event"
                if native_return
                else ("runner-wrapper-return" if wrapper_return else "native-as-dict-return"),
            )
        comparator = (module in COMPARATORS or module == "__main__") and function in {
            "compare",
            "differences",
            "compare_five_fields",
        }
        if event == "call" and comparator and is_runner(parent):
            assert self.count in self.raw_cases, (
                "No opaque evaluator/wrapper return captured before comparison"
            )
            selected, key = self.capture(frame, frame.f_locals["actual"], "comparison-entry")
            expected = frame.f_locals.get("expected", frame.f_locals.get("case"))
            (selected / "comparison-input.json").write_text(
                json.dumps(expected, allow_nan=False) + "\n"
            )
            record = {**key, "ordinal": self.count, "actual": frame.f_locals["actual"]}
            self.records.write(json.dumps(record, allow_nan=False) + "\n")
            self.records.flush()
            prior = parent.f_locals.get("errors", []) if parent is not None else []
            (selected / "prior-runner-errors.json").write_text(json.dumps(prior) + "\n")
            if prior:
                raise FirstMismatch(f"{key}: runner schema errors before comparator: {prior!r}")
            self.pending[id(frame)] = selected, key
        elif event == "return" and id(frame) in self.pending:
            selected, key = self.pending.pop(id(frame))
            prior = parent.f_locals.get("errors", []) if parent is not None else []
            result = {"returnedDifferences": value, "priorRunnerErrors": prior}
            (selected / "comparison-return.json").write_text(json.dumps(result) + "\n")
            if not isinstance(value, list) or value or prior:
                raise FirstMismatch(f"{key}: {result!r}")
            self.count += 1
            (self.output / "progress.json").write_text(json.dumps({"compared": self.count}) + "\n")
        elif (
            event == "call"
            and module == "__main__"
            and function == "result_record"
            and frame.f_locals["errors"]
        ):
            failure = {name: frame.f_locals[name] for name in ["rule_id", "case_id", "errors"]}
            (self.output / "first-result-record-failure.json").write_text(
                json.dumps(failure) + "\n"
            )
            raise FirstMismatch(str(failure))

    def trace(self, frame, event, value):
        module = frame.f_globals.get("__name__", "")
        if event == "call":
            return self.trace if (module, frame.f_code.co_name) in PUBLIC else None
        if event == "exception":
            kind, error, tb = value
            parent = runner(frame.f_back)
            if parent is not None:
                selected = self.output / f"{self.count:04d}"
                selected.mkdir(exist_ok=True)
                opaque = selected / f"exception-{self.sequence:04d}.pickle"
                self.sequence += 1
                opaque.write_bytes(pickle.dumps(error, protocol=5))
                key = identity(parent)
                self.exceptions.write(
                    json.dumps(
                        {
                            **key,
                            "sourceType": kind.__module__ + "." + kind.__qualname__,
                            "message": str(error),
                            "traceback": "".join(traceback.format_exception(kind, error, tb)),
                            "opaqueFile": str(opaque),
                            "scope": "ACTUAL_EXCEPTION_EVENT_NOT_FINAL_RESPONSE",
                            "nativeFields": {
                                name: getattr(error, name)
                                for name in ["code", "path", "sqlstate"]
                                if hasattr(error, name)
                            },
                        }
                    )
                    + "\n"
                )
                self.exceptions.flush()
        return self.trace

    def close(self):
        self.records.close()
        self.stages.close()
        self.exceptions.close()
