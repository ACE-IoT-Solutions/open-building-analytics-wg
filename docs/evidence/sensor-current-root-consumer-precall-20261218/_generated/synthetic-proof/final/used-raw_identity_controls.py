"""Synthetic-only opaque-byte preservation before failed identity or membership."""

import importlib.util
import json
from pathlib import Path
import pickle
import sys


def main():
    source, output = map(Path, sys.argv[1:])
    output.mkdir(exist_ok=False)
    spec = importlib.util.spec_from_file_location("owned_observer", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for label, case in [("wrong-membership", {"id": "actual-case"}), ("missing-identity", {})]:
        root = output / label
        root.mkdir()
        namespace = {"__name__": "open_building_analytics.engine"}
        exec("def run(): return {'raw': [True]}", namespace)
        caller = {"__name__": "__main__", "evaluator": namespace["run"], "CASE": case}
        exec(
            "def main():\n    card={'id':'synthetic','pipeline':{}}\n    case=CASE\n    return evaluator()",
            caller,
        )
        observer = module.Observer(root, [{"ruleId": "synthetic", "caseId": "expected-case"}])
        caught = None
        sys.setprofile(observer.profile)
        try:
            caller["main"]()
        except BaseException as error:
            caught = {"type": type(error).__name__, "message": str(error)}
        finally:
            sys.setprofile(None)
            observer.close()
        files = list(root.rglob("*.pickle"))
        raw_equal = len(files) == 1 and files[0].read_bytes() == pickle.dumps(
            {"raw": [True]}, protocol=5
        )
        (root / "observed.json").write_text(
            json.dumps({"caught": caught, "rawBytesExact": raw_equal}, indent=2) + "\n"
        )
        assert raw_equal and caught is not None and observer.count == 0
    assert not any(
        name == "pandas" or name == "numpy" or name.startswith("open_building_analytics")
        for name in sys.modules
    )
    (output / "complete.json").write_text('{"controls":2,"syntheticOnly":true}\n')


if __name__ == "__main__":
    main()
