"""Synthetic observer-only controls. No real SDK/scientific import or evaluation."""

import json
from pathlib import Path
import sys
import types

sys.path.insert(0, str(Path(__file__).parent))
from observer_core import FirstMismatch, Observer


def module(name, source, **values):
    result = types.ModuleType(name)
    result.__dict__.update(values)
    exec(compile(source, "<synthetic:" + name + ">", "exec"), result.__dict__)
    return result


def execute(out, name, runner, count=1, expected_exception=None):
    path = out / name
    path.mkdir()
    required = [{"ruleId": "synthetic", "caseId": str(i)} for i in range(count)]
    observer = Observer(path, required)
    caught = None
    sys.setprofile(observer.profile)
    sys.settrace(observer.trace)
    try:
        runner()
    except BaseException as error:
        caught = error
    finally:
        sys.setprofile(None)
        sys.settrace(None)
        observer.close()
    if expected_exception is None:
        assert caught is None and observer.count == count
    else:
        assert type(caught) is expected_exception
    stages = [
        json.loads(line) for line in (path / "capture-stages-first.jsonl").read_text().splitlines()
    ]
    return observer, stages


def main():
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=False)
    assert not any(
        name == "pandas" or name == "numpy" or name.startswith("open_building_analytics")
        for name in sys.modules
    )
    public = module(
        "open_building_analytics.unitary_szvav.public",
        'def evaluate_request(*args): return {"ok": True}',
    )
    compare = module(
        "conformance.unitary_fcu",
        'def compare(actual, expected): return [] if actual == expected else ["difference"]',
    )
    source = """def run():
    rule_id = 'synthetic'
    case = {'id': '0'}
    actual = evaluator(rule_id, '{}')
    errors = compare(actual, {'ok': True})
"""
    caller = module(
        "conformance.profile_runner",
        source,
        evaluator=public.evaluate_request,
        compare=compare.compare,
    )
    observer, stages = execute(out, "sz-alias", caller.run)
    assert [row["stage"] for row in stages] == ["native-return-event", "comparison-entry"]
    assert observer.count == 1
    early = module(
        "open_building_analytics.chilled_water", 'def evaluate_exact(*args): return {"raw": [True]}'
    )
    source = """def _python_evaluate(raw):
    return evaluator(raw)
def run():
    rule = 'synthetic'
    row = {'caseId': '0'}
    actual = _python_evaluate('{}')
    raise RuntimeError('synthetic schema failure before comparator')
"""
    caller = module(
        "conformance.chilled_water", source, evaluator=early.evaluate_exact, RULE="synthetic"
    )
    observer, stages = execute(
        out, "schema-before-compare", caller.run, expected_exception=RuntimeError
    )
    assert observer.count == 0
    assert [row["stage"] for row in stages] == ["native-return-event", "runner-wrapper-return"]
    opaque = module(
        "open_building_analytics.engine",
        "def run(*args): return value",
        value=types.SimpleNamespace(raw=[True]),
    )
    projected = module(
        "open_building_analytics.core.result", 'def as_dict(value): return {"raw": value.raw}'
    )
    source = """def main():
    card = {'id': 'synthetic'}
    case = {'id': '0'}
    actual = project(evaluator())
    errors = compare(actual, {'raw': [True]})
"""
    caller = module(
        "__main__", source, evaluator=opaque.run, project=projected.as_dict, compare=compare.compare
    )
    observer, stages = execute(out, "opaque-before-projection", caller.main)
    assert [row["stage"] for row in stages] == [
        "native-return-event",
        "native-as-dict-return",
        "comparison-entry",
    ]
    assert stages[0]["opaqueType"] == "types.SimpleNamespace" and "jsonFile" not in stages[0]
    failing = module(
        "conformance.unitary_szvav", 'def compare(actual, expected): return ["synthetic mismatch"]'
    )
    source = """def run():
    rule_id = 'synthetic'
    for i in range(2):
        case = {'id': str(i)}
        actual = evaluator(rule_id, '{}')
        errors = compare(actual, {})
"""
    caller = module(
        "conformance.profile_runner",
        source,
        evaluator=public.evaluate_request,
        compare=failing.compare,
    )
    observer, stages = execute(
        out, "first-stop", caller.run, count=2, expected_exception=FirstMismatch
    )
    assert observer.count == 0 and {row["caseId"] for row in stages} == {"0"}
    source = """def run():
    rule_id = 'synthetic'
    case = {'id': '0'}
    actual = {'ok': True}
    errors = compare(actual, {})
"""
    caller = module("conformance.profile_runner", source, compare=compare.compare)
    observer, stages = execute(
        out, "missing-return-guard", caller.run, expected_exception=AssertionError
    )
    assert observer.count == 0 and not stages
    entries = []
    body = module(
        "conformance.chilled_water",
        "def compare(actual, expected):\n    entries.append(True)\n    return []",
        entries=entries,
    )
    source = """def run():
    rule = 'synthetic'
    row = {'caseId': '0'}
    actual = evaluator('{}')
    errors = ['synthetic schema error']
    errors += compare(actual, {})
"""
    caller = module(
        "conformance.chilled_water",
        source,
        evaluator=early.evaluate_exact,
        compare=body.compare,
        RULE="synthetic",
    )
    observer, stages = execute(
        out, "schema-errors-stop-before-compare", caller.run, expected_exception=FirstMismatch
    )
    assert not entries and observer.count == 0
    assert not any(
        name == "pandas" or name == "numpy" or name.startswith("open_building_analytics")
        for name in sys.modules
    )
    (out / "complete.json").write_text(
        json.dumps(
            {"controls": 6, "realSdkImports": 0, "scientificCalls": 0, "syntheticOnly": True},
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
