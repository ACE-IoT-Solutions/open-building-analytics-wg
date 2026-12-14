"""Explicit isolated CDL2 typed-card compiler runner; no host observation arithmetic."""

import fnmatch
import json
from pathlib import Path
import sys
from packages.cdl.runner import PACKAGE, Parser, execute, write_json
from packages.cdl.provenance import begin, stable
from packages.cdl.admission import catalog, case_sources, validate_results
from packages.cdl.execution import verify_execution
from packages.cdl.transport import InputError, case, csv_frames, read_json


def registry(root):
    return {identifier: record[0] for identifier, record in catalog(root).items()}


def bind(card, case_id, frames, overrides, expected=None, tolerance=0):
    if "profile" in card["pipeline"]:
        raise InputError(
            "not_implemented", "/rule", "No approved CDL mapping for this source profile"
        )
    value = case(card, case_id, frames, overrides, expected, tolerance)
    value.update(card=card, generated=True, source="typed-card-compiler")
    return value


def collect(root, pattern, candidate=False):
    found = False
    result = []
    for identifier, (card, directory) in catalog(root).items():
        if not fnmatch.fnmatchcase(identifier, pattern):
            continue
        found = True
        entry = card["implementations"]["cdl"]
        if entry["status"] == "not_implemented" and (
            not candidate or entry.get("expressible") is False
        ):
            continue
        for source, definition in case_sources(directory):
            tolerance = definition.get("tolerance", 0)
            if isinstance(tolerance, dict):
                tolerance = tolerance.get("absoluteSeconds", 0)
            result.append(
                bind(
                    card,
                    definition["id"],
                    csv_frames(source.parent / "input.csv", card),
                    definition.get("params", {}),
                    read_json(source.parent / "expected.json"),
                    tolerance,
                )
            )
    if not found:
        raise InputError("not_implemented", "/rules", "Selector matches no catalog card")
    return result


def main(argv=None):
    parser = Parser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--artifacts", type=Path, default=PACKAGE / "build/generated2/replay")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=Parser)
    replay = commands.add_parser("conformance")
    replay.add_argument("--rules", default="*")
    replay.add_argument(
        "--candidate-generated",
        action="store_true",
        help="Explicit isolated replay; does not change card capability claims",
    )
    replay.add_argument("--out", type=Path, required=True)
    commands.add_parser("list")
    description = commands.add_parser("describe")
    description.add_argument("--rule", required=True)
    single = commands.add_parser("run")
    single.add_argument("--rule", required=True)
    single.add_argument("--input", type=Path, required=True)
    single.add_argument("--params", type=Path)
    single.add_argument("--out", type=Path, required=True)
    try:
        args = parser.parse_args(argv)
        root = args.root.resolve()
        if args.command in {"list", "describe"}:
            cards = registry(root)
            if args.command == "describe" and args.rule not in cards:
                raise InputError("not_implemented", "/rule", "Unknown card")
            print(
                json.dumps(
                    list(cards.values()) if args.command == "list" else cards[args.rule], indent=2
                )
            )
            return 0
        args.out.unlink(missing_ok=True)
        before = begin(root, __file__, "generator/run.py")
        if args.command == "conformance":
            bundle = collect(root, args.rules, args.candidate_generated)
        else:
            cards = registry(root)
            if args.rule not in cards:
                raise InputError("not_implemented", "/rule", "Unknown card")
            card = cards[args.rule]
            if "profile" in card["pipeline"]:
                raise InputError(
                    "not_implemented", "/rule", "No approved CDL mapping for this source profile"
                )
            bundle = [
                bind(
                    card,
                    "cli",
                    csv_frames(args.input, card),
                    read_json(args.params) if args.params else {},
                )
            ]
        stable(root, __file__, "generator/run.py", before)
        result = execute(bundle, args.artifacts.resolve())
        stable(root, __file__, "generator/run.py", before)
        validate_results(bundle, result)
        verify_execution(result)
        if args.command == "run":
            row = result["cases"][0]
            if "unsupported" in row:
                raise InputError("unsupported_profile", "/", row["unsupported"])
            stable(root, __file__, "generator/run.py", before)
            verify_execution(result)
            write_json(args.out, row["actual"])
        else:
            rows = [
                {
                    "ruleId": r["ruleId"],
                    "caseId": r["caseId"],
                    "level": 2,
                    "pass": r.get("pass", False),
                    "differences": r.get("differences", [r.get("unsupported", "Runtime failed")]),
                    "implementationVersion": result["implementationVersion"],
                    "runtimeVersion": result["runtimeVersion"],
                }
                for r in result["cases"]
            ]
            stable(root, __file__, "generator/run.py", before)
            verify_execution(result)
            write_json(
                args.out,
                {
                    "language": "cdl",
                    "engine": "published-cdl-exec-0.2.0/generated-candidate"
                    if args.candidate_generated
                    else "published-cdl-exec-0.2.0/generated",
                    "corpusDigest": before["corpus"],
                    "results": rows,
                },
            )
        return int(bool(result["failed"] or result["unsupported"]))
    except InputError as error:
        print(json.dumps({"error": error.record}), file=sys.stderr)
        return 2
    except (OSError, KeyError, TypeError, ValueError) as error:
        print(
            json.dumps({"error": {"code": "invalid_shape", "path": "/", "message": str(error)}}),
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
