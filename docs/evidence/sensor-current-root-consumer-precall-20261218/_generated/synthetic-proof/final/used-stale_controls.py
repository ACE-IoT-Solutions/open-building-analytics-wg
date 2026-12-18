"""Frozen synthetic-only case-local selection and raw-before-identity controls."""

import importlib.util
import json
from pathlib import Path
import sys
import types


def main():
    observer_file, output = map(Path, sys.argv[1:])
    output.mkdir(exist_ok=False)
    spec = importlib.util.spec_from_file_location("owned_observer", observer_file)
    observer_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(observer_module)
    controls = []
    for label, pipeline in [
        ("generic", {}),
        ("mzvav", {"providedState": {}}),
        ("vpacc", {"vpacc": {}}),
        ("aircx", {"aircx": {}}),
        ("economizer", {"economizerScreening": {}}),
        ("source-screening", {"sourceScreening": {}}),
        ("source-profile", {"profile": {}}),
        ("apar", {"apar": {}}),
        ("schedule", {"scheduleRuntime": {}}),
        ("reset-trim", {"resetTrim": {}}),
    ]:
        controls.append(
            {
                "label": label,
                "module": "__main__",
                "card": {"id": "synthetic", "pipeline": pipeline},
                "expectedVariable": "literal" if label in {"schedule", "reset-trim"} else "case",
            }
        )
    controls.append(
        {
            "label": "fcu",
            "module": "__main__",
            "card": {"id": "g36.fcu.fc01", "pipeline": {}},
            "expectedVariable": "literal",
        }
    )
    for label, module, variable in [
        ("sz", "conformance.profile_runner", "case"),
        ("oa", "conformance.minimum_oa", "row"),
        ("chw", "conformance.chilled_water", "row"),
        ("cw", "conformance.condenser_water", "case"),
    ]:
        controls.append(
            {
                "label": label,
                "module": module,
                "card": {"id": "synthetic", "pipeline": {}},
                "expectedVariable": variable,
            }
        )
    raw_results = []
    for record in controls:
        here = output / record["label"]
        here.mkdir()
        caller = types.ModuleType(record["module"])
        public = types.ModuleType("open_building_analytics.engine")
        exec("def run(*args): return {'opaqueActual': True}", public.__dict__)
        comparator = types.ModuleType("conformance.unitary_fcu")
        exec("def compare(actual, expected): return []", comparator.__dict__)
        rule = record["card"]["id"]
        locals_source = "\n".join(
            f"    {name} = {{'id': '{name}-id', 'caseId': '{name}-id', 'case_id': '{name}-id'}}"
            for name in ["literal", "case", "row"]
        )
        caller.__dict__.update(
            evaluator=public.run, compare=comparator.compare, CARD=record["card"], RULE=rule
        )
        name = "main" if record["module"] == "__main__" else "run"
        source = f"def {name}():\n    card = CARD\n    rule = RULE\n    rule_id = RULE\n{locals_source}\n    actual = evaluator()\n    errors = compare(actual, {{}})\n"
        exec(compile(source, "<frozen-synthetic-stale>", "exec"), caller.__dict__)
        required = [{"ruleId": rule, "caseId": record["expectedVariable"] + "-id"}]
        observer = observer_module.Observer(here, required)
        caught = None
        sys.setprofile(observer.profile)
        try:
            getattr(caller, name)()
        except BaseException as error:
            caught = {"type": type(error).__name__, "message": str(error)}
        finally:
            sys.setprofile(None)
            observer.close()
        result = {
            **record,
            "expected": required,
            "compared": observer.count,
            "exception": caught,
            "opaqueFiles": [str(p.relative_to(here)) for p in here.rglob("*.pickle")],
        }
        (here / "observed.json").write_text(json.dumps(result, indent=2) + "\n")
        raw_results.append(result)
    (output / "observed.json").write_text(json.dumps(raw_results, indent=2) + "\n")
    assert all(row["compared"] == 1 and row["exception"] is None for row in raw_results)
    assert not any(
        name == "pandas" or name == "numpy" or name.startswith("open_building_analytics")
        for name in sys.modules
    )


if __name__ == "__main__":
    main()
