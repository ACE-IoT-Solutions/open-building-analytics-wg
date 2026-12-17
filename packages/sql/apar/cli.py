"""Availability-first file/stdin console transport; outputs are never overwritten."""

import argparse
import json
import sys
from contextlib import nullcontext
from pathlib import Path

from . import api, metadata
from .contract import resolve
from .values import AparError, decode, fail


def arguments():
    parser = argparse.ArgumentParser(description="Educational native SQL APAR batch screening")
    parser.add_argument("--rule", required=True)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--format", choices=("json", "csv"), default="json")
    parser.add_argument("--binding")
    parser.add_argument("--params")
    parser.add_argument("--clock", choices=("numeric", "utc", "nanoseconds"), default="utc")
    parser.add_argument("--dsn")
    parser.add_argument("--out")
    return parser.parse_args()


def main():
    args = arguments()
    try:
        # No input/config/output file access, stdin read or DB import before this.
        card, rule, backend = metadata.preflight(args.rule, args.profile)
        if args.out and Path(args.out).exists():
            fail("/out", "Refuse an existing output file")
        binding, params = None, None
        if args.format == "csv":
            if not args.binding:
                fail("/aparBinding", "CSV requires an explicit binding file")
            binding = decode(Path(args.binding).read_bytes())
            params = decode(Path(args.params).read_bytes()) if args.params else None
            resolve(card, rule, params, binding, lexical=True)
        elif args.binding or args.params:
            fail("", "JSON requests carry their own binding and parameters")
        source = sys.stdin.buffer.read() if args.input == "-" else Path(args.input).read_bytes()
        if args.format == "csv":
            body = api._csv_admitted(
                card,
                rule,
                backend,
                source,
                params,
                binding,
                False,
                args.dsn,
                args.clock,
                lexical=True,
            )
        else:
            body = api.evaluate_json(args.rule, source, profile=args.profile, dsn=args.dsn)
    except AparError as error:
        # Boundary errors are output data; OS/backend failures remain process failures.
        body = {
            "ruleId": args.rule if args.rule in metadata.IDS else None,
            "error": error.record(),
        }
        json.dump(body, sys.stdout, ensure_ascii=True, allow_nan=False)
        sys.stdout.write("\n")
        sys.stdout.flush()
        return 2
    context = Path(args.out).open("x", encoding="utf-8") if args.out else nullcontext(sys.stdout)
    with context as stream:
        json.dump(body, stream, ensure_ascii=True, allow_nan=False)
        stream.write("\n")
        stream.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
