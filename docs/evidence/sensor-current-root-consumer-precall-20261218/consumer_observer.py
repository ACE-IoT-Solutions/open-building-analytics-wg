"""UNEXECUTED installed CLI with observer-only return/comparison capture stages."""

import argparse
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--selector", choices=["normal", "szvav", "oa1", "chw1", "cw3"], required=True
    )
    parser.add_argument("--go", required=True)
    args = parser.parse_args()
    assert args.go == "ROOT_REVIEWED_CURRENT_CORRECTED_CONSUMER"
    plan = json.loads((HERE / "_generated/plan.json").read_bytes())
    target = Path(plan["target"])
    runtime = Path(plan["runtimeRoot"])
    context = Path(plan["context"])
    site = context / ".installed/wheel"
    output = target / ("actual-" + args.selector + "-first")
    output.mkdir(exist_ok=False)
    expected = plan["consumers"][args.selector]
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization == 0
    sys.path.insert(0, str(HERE))
    from observer_core import Observer

    observer = Observer(output, expected["membership"])
    sys.path[:0] = [str(site), str(runtime / "dependencies"), str(context)]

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
    sys.setprofile(observer.profile)
    sys.settrace(observer.trace)
    try:
        runpy.run_module("open_building_analytics.conformance", run_name="__main__", alter_sys=True)
    except SystemExit as error:
        if error.code not in (None, 0):
            raise
    finally:
        sys.setprofile(None)
        sys.settrace(None)
        observer.close()
        origins = {
            name: str(getattr(module, "__file__", ""))
            for name, module in sys.modules.items()
            if name.startswith("open_building_analytics")
        }
        (output / "sdk-origins.json").write_text(json.dumps(origins, indent=2) + "\n")
    assert not observer.pending and observer.count == len(expected["membership"])
    assert all(Path(path).is_relative_to(site) for path in origins.values() if path)
    report = json.loads((output / "report.json").read_bytes())
    assert [
        {"ruleId": row["ruleId"], "caseId": row["caseId"]} for row in report["results"]
    ] == expected["membership"]
    assert all(row["pass"] and not row["differences"] for row in report["results"])
    import jsonschema

    if args.selector == "normal":
        from conformance.provenance import corpus_digest

        jsonschema.validate(
            report, json.loads((context / "conformance/results.schema.json").read_bytes())
        )
        assert report["corpusDigest"] == corpus_digest(context, "python") == expected["priorDigest"]
    else:
        from conformance.profiles import validate_report

        assert validate_report(report, context)
        assert report["corpusDigest"] == expected["priorDigest"]
    (output / "complete.json").write_text(
        json.dumps(
            {
                "selector": args.selector,
                "cases": observer.count,
                "actualCliExecutedOnce": True,
                "opaqueReturnBeforeRunnerSchemaAndComparison": True,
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
