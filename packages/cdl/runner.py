"""Public transport CLI for handwritten standard-block CDL profiles."""

import argparse
import fnmatch
import json
from pathlib import Path
import sys
import tempfile

from packages.cdl.provenance import digest as digest, begin, stable
from packages.cdl.admission import catalog, case_sources, validate_results
from packages.cdl.execution import execute, verify_execution

from packages.cdl.transport import InputError, case, cards, csv_frames, read_json

PACKAGE = Path(__file__).resolve().parent


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise InputError("invalid_arguments", "/", message)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(json.dumps(value, indent=2, allow_nan=False) + "\n")
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def collect(root, pattern, candidate=False):
    result = []
    matched = False
    handwritten = cards(root)
    for card, directory in catalog(root).values():
        if not fnmatch.fnmatchcase(card["id"], pattern):
            continue
        matched = True
        if candidate and card["id"] not in handwritten:
            continue
        if card["implementations"]["cdl"]["status"] == "not_implemented":
            if not (candidate and card["id"] in handwritten):
                continue
        for source, definition in case_sources(directory):
            tolerance = definition.get("tolerance", 0)
            if isinstance(tolerance, dict):
                tolerance = tolerance.get("absoluteSeconds", 0)
            result.append(
                case(
                    card,
                    definition["id"],
                    csv_frames(source.parent / "input.csv", card),
                    definition.get("params", {}),
                    read_json(source.parent / "expected.json"),
                    tolerance,
                )
            )
    if not matched:
        raise InputError("not_implemented", "/rules", "Selector matches no catalog card")
    return result


def main(argv=None):
    parser = Parser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, required=True, help="Full isolated repository snapshot"
    )
    parser.add_argument("--artifacts", type=Path, default=PACKAGE / "build/generated/replay")
    parser.add_argument(
        "--binary",
        type=Path,
        help="Optional debug binary for run only; forbidden for conformance reports",
    )
    commands = parser.add_subparsers(dest="command", required=True, parser_class=Parser)
    replay = commands.add_parser("conformance")
    replay.add_argument("--rules", default="*")
    replay.add_argument(
        "--candidate-handwritten",
        action="store_true",
        help="Explicit isolated pre-admission replay of the three known builders",
    )
    replay.add_argument("--out", type=Path, required=True)
    run = commands.add_parser("run")
    run.add_argument("--rule", required=True)
    run.add_argument("--input", type=Path, required=True)
    run.add_argument("--params", type=Path)
    run.add_argument("--out", type=Path, required=True)
    try:
        args = parser.parse_args(argv)
        root = args.root.resolve()
        args.out.unlink(missing_ok=True)
        before = begin(root, __file__, "runner.py")
        if args.command == "conformance" and args.binary is not None:
            raise InputError(
                "unverifiable_runtime",
                "/binary",
                "Conformance always uses locked Cargo execution",
            )
        if args.command == "conformance":
            bundle = collect(root, args.rules, args.candidate_handwritten)
        else:
            registry = cards(root)
            if args.rule not in registry:
                raise InputError("not_implemented", "/rule", "Unknown handwritten CDL rule")
            card = registry[args.rule]
            bundle = [
                case(
                    card,
                    "cli",
                    csv_frames(args.input, card),
                    read_json(args.params) if args.params else {},
                )
            ]
        stable(root, __file__, "runner.py", before)
        value = execute(
            bundle,
            args.artifacts.resolve(),
            args.binary.resolve() if args.binary else None,
        )
        stable(root, __file__, "runner.py", before)
        validate_results(bundle, value)
        verify_execution(value, canonical=args.binary is None)
        if args.command == "run":
            row = value["cases"][0]
            if "unsupported" in row:
                raise InputError("unsupported_profile", "/", row["unsupported"])
            stable(root, __file__, "runner.py", before)
            verify_execution(value, canonical=args.binary is None)
            write_json(args.out, row["actual"])
        else:
            rows = []
            for row in value["cases"]:
                rows.append(
                    {
                        "ruleId": row["ruleId"],
                        "caseId": row["caseId"],
                        "level": 2,
                        "pass": row.get("pass", False),
                        "differences": row.get(
                            "differences", [row.get("unsupported", "Runtime failed")]
                        ),
                        "implementationVersion": value["implementationVersion"],
                        "runtimeVersion": value["runtimeVersion"],
                    }
                )
            stable(root, __file__, "runner.py", before)
            verify_execution(value)
            write_json(
                args.out,
                {
                    "language": "cdl",
                    "engine": "published-cdl-exec-0.2.0/candidate"
                    if args.candidate_handwritten
                    else "published-cdl-exec-0.2.0",
                    "corpusDigest": before["corpus"],
                    "results": rows,
                },
            )
        return 1 if value["failed"] or value["unsupported"] else 0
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
