"""Run shared golden vectors against the Python implementation."""

import argparse
import fnmatch
import json
import platform
import sys
from pathlib import Path

from . import __version__, run
from .cards import repository_root
from .core.csv_ingress import read_numeric_csv
from .core.timebase import utc_index


def compare(actual, expected, tolerance, *, strict=False):
    errors = []
    for field in ("raw", "confirmed"):
        if actual[field] != expected[field]:
            errors.append(f"{field}: expected {expected[field]!r}, got {actual[field]!r}")
    for key, value in expected["summary"].items():
        observed = actual["summary"].get(key)
        equal = observed == value
        if (
            not strict
            and "profileId" not in expected
            and key.endswith("Seconds")
            and isinstance(observed, (int, float))
        ):
            equal = abs(observed - value) <= tolerance
        if not equal:
            errors.append(f"summary.{key}: expected {value!r}, got {observed!r}")
    for key in ("profileId", "sourceSummary"):
        if key in expected and actual.get(key) != expected[key]:
            errors.append(f"{key}: expected {expected[key]!r}, got {actual.get(key)!r}")
    return errors


def result_record(rule_id, case_id, errors):
    return {
        "ruleId": rule_id,
        "caseId": case_id,
        "level": 2,
        "pass": not errors,
        "differences": errors,
        "implementationVersion": __version__,
        "runtimeVersion": platform.python_version(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rules", default="*")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--diagnostics-out", type=Path)
    parser.add_argument("--profile")
    args = parser.parse_args()
    root = repository_root()
    sys.path.insert(0, str(root))
    if args.profile:
        if args.rules != "*":
            raise ValueError(
                "Profile reports require the complete registered manifest; omit --rules"
            )
        from conformance.profile_runner import run as run_profile

        report, diagnostics = run_profile(root, args.profile, "python")
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2) + "\n")
        if args.diagnostics_out:
            args.diagnostics_out.write_text(json.dumps(diagnostics, indent=2) + "\n")
        return int(any(not row["pass"] for row in report["results"]))
    from conformance.provenance import corpus_digest

    results = []
    diagnostics = []
    for path in sorted((root / "rules").rglob("card.yaml")):
        card = json.loads(path.read_text())
        if not fnmatch.fnmatchcase(card["id"], args.rules):
            continue
        if card["implementations"]["python"]["status"] == "not_implemented":
            continue
        if card["id"] in {f"g36.fcu.fc{i:02d}" for i in range(1, 6)}:
            from conformance.unitary_fcu import native_cases, compare as compare_fcu
            from .unitary_fcu.public import evaluate_request

            from conformance.unitary_fcu_scoped import cases as scoped_cases
            from conformance.unitary_fcu_scoped import differences as scoped_differences

            for literal in [*native_cases(root, card["id"]), *scoped_cases(root, card["id"])]:
                actual = evaluate_request(card["id"], literal["request"])
                errors = (
                    scoped_differences(actual, literal)
                    if "scope" in literal
                    else compare_fcu(actual, literal["expected"])
                )
                diagnostics.append(
                    {"ruleId": card["id"], "caseId": literal["id"], "unitaryFCUExecution": actual}
                )
                results.append(result_record(card["id"], literal["id"], errors))
            continue
        if "scheduleRuntime" in card["pipeline"]:
            from conformance.schedule_runtime import compare as compare_schedule
            from conformance.schedule_runtime import decode_case as decode_schedule
            from .schedule_runtime import evaluate_request

            for request_path in sorted(path.parent.glob("vectors/*/request.json")):
                literal = decode_schedule(request_path, card["id"], root=root)
                actual = evaluate_request(card["id"], literal["request"])
                errors = compare_schedule(actual, literal["expected"])
                diagnostics.append(
                    {
                        "ruleId": card["id"],
                        "caseId": literal["id"],
                        "scheduleRuntimeExecution": actual,
                    }
                )
                results.append(result_record(card["id"], literal["id"], errors))
            continue
        for case_path in sorted(path.parent.glob("vectors/*/case.json")):
            case = json.loads(case_path.read_text())
            errors = []
            if "resetTrim" in card["pipeline"]:
                from conformance.reset_trim import compare as compare_reset_trim
                from conformance.reset_trim import decode_case as decode_reset_trim
                from .reset_trim import evaluate_request

                literal = decode_reset_trim(case_path, card["id"], root=root)
                actual = evaluate_request(literal["request"])
                errors = compare_reset_trim(actual, literal["expected"])
                diagnostics.append(
                    {
                        "ruleId": card["id"],
                        "caseId": literal["case_id"],
                        "resetTrimExecution": actual,
                    }
                )
                results.append(result_record(card["id"], literal["case_id"], errors))
                continue
            expected = json.loads((case_path.parent / "expected.json").read_text())
            if "vpacc" in card["pipeline"]:
                from conformance.vpacc import compare as compare_vpacc
                from conformance.vpacc import decode_case as decode_vpacc
                from conformance.vpacc import rich_expected
                from .vpacc import evaluate_request

                actual = evaluate_request(decode_vpacc(case_path))
                errors = compare_vpacc(actual, rich_expected(root, case_path))
                diagnostics.append(
                    {"ruleId": card["id"], "caseId": case["id"], "vpaccExecution": actual}
                )
                results.append(result_record(card["id"], case["id"], errors))
                continue
            if "aircx" in card["pipeline"]:
                from conformance.aircx import compare as compare_aircx
                from conformance.aircx import decode_case, decode_expected
                from .aircx import evaluate_condition

                try:
                    frame = decode_case(case)
                    actual = evaluate_condition(
                        card["id"],
                        frame,
                        aircx_binding=case["binding"],
                        parameters=case.get("parameters"),
                    )
                    errors = compare_aircx(actual, decode_expected(expected, frame))
                    diagnostics.append(
                        {"ruleId": card["id"], "caseId": case["id"], "aircxExecution": actual}
                    )
                except (ValueError, KeyError, NotImplementedError) as error:
                    errors = [str(error)]
                results.append(result_record(card["id"], case["id"], errors))
                continue
            if "economizerScreening" in card["pipeline"]:
                from conformance.economizer import compare as compare_economizer
                from conformance.economizer import decode_case as decode_economizer
                from conformance.economizer import pandas_frame
                from .economizer_screening import EconomizerError, evaluate_exact

                try:
                    request = decode_economizer(case_path, card["id"])
                    try:
                        actual = evaluate_exact(
                            card["id"],
                            pandas_frame(request["frame"]),
                            request["params"],
                            economizer_binding=request["economizerBinding"],
                            weather=pandas_frame(request["weather"])
                            if "weather" in request
                            else None,
                        )
                    except EconomizerError as error:
                        actual = {"error": {"code": error.code, "path": error.path}}
                        if error.sqlstate is not None:
                            actual["error"]["sqlstate"] = error.sqlstate
                    errors = compare_economizer(actual, expected)
                    diagnostics.append(
                        {
                            "ruleId": card["id"],
                            "caseId": case["id"],
                            "economizerExecution": actual,
                        }
                    )
                except (ValueError, KeyError, NotImplementedError) as error:
                    errors = [str(error)]
                results.append(result_record(card["id"], case["id"], errors))
                continue
            try:
                if "apar" in card["pipeline"]:
                    from .apar.csv_ingress import read_apar_csv

                    frame = read_apar_csv(case_path.parent / "input.csv")
                elif "sourceScreening" in card["pipeline"]:
                    from .source_screening.frame import csv_frame

                    frame = csv_frame(case_path.parent / "input.csv")
                elif "profile" in card["pipeline"]:
                    from .source_profile import read_source_csv

                    frame = read_source_csv(case_path.parent / "input.csv")
                else:
                    frame = read_numeric_csv(case_path.parent / "input.csv")
                    frame.index = utc_index(frame.pop("timestamp_utc"))
                parameters = dict(case.get("params", {}))
                if (
                    "profile" in card["pipeline"] or "sourceScreening" in card["pipeline"]
                ) and case.get("pollSeconds") is not None:
                    parameters["pollSeconds"] = case["pollSeconds"]
                arguments = (
                    {"apar_binding": case.get("aparBinding")} if "apar" in card["pipeline"] else {}
                )
                if "sourceScreening" in card["pipeline"]:
                    arguments = {"screening_binding": case["screeningBinding"]}
                if "sourceScreening" in card["pipeline"]:
                    from .source_screening.public import evaluate_exact

                    actual = evaluate_exact(card["id"], frame, parameters, **arguments)
                else:
                    actual = run(card["id"], frame, parameters, **arguments).as_dict()
                diagnostics.append(
                    {
                        "ruleId": card["id"],
                        "caseId": case["id"],
                        "diagnostics": actual.get("diagnostics", {}),
                        **(
                            {"sourceExecution": actual["sourceExecution"]}
                            if "sourceExecution" in actual
                            else {}
                        ),
                    }
                )
                tolerance = case.get("tolerance", 0)
                if isinstance(tolerance, dict):
                    tolerance = tolerance.get("absoluteSeconds", 0)
                if "sourceScreening" in card["pipeline"]:
                    from .source_screening.comparison import compare_five_fields

                    errors = compare_five_fields(actual, expected)
                else:
                    errors = compare(actual, expected, tolerance, strict="apar" in card["pipeline"])
            except (ValueError, KeyError, NotImplementedError) as error:
                errors = [str(error)]
            results.append(result_record(card["id"], case["id"], errors))
    if not results:
        print("not_implemented: selector has no native Python capability", file=sys.stderr)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(
            {
                "language": "python",
                "corpusDigest": corpus_digest(root, "python"),
                "results": results,
            },
            indent=2,
        )
        + "\n"
    )
    failed = [result for result in results if not result["pass"]]
    if args.diagnostics_out:
        args.diagnostics_out.parent.mkdir(parents=True, exist_ok=True)
        args.diagnostics_out.write_text(
            "[\n" + ",\n".join(json.dumps(item) for item in diagnostics) + "\n]\n"
        )
    for result in failed:
        print(f"{result['ruleId']} / {result['caseId']}: {result['differences']}")
    print(f"Python conformance: {len(results) - len(failed)}/{len(results)} passed")
    raise SystemExit(1 if failed or not results else 0)


if __name__ == "__main__":
    main()
