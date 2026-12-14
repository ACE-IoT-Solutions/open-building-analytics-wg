"""Standalone source-profile CLI. Successful output only; no global capability mutation."""

import argparse
import json
from pathlib import Path
import sys

from .api import ROOT, evaluate, list_rules
from .conformance import run
from .transport import ProfileError, read_csv


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument(
        "--rule", action="append", help="Exact rule for run, glob selector for conformance"
    )
    parser.add_argument(
        "--input", type=Path, help="Canonical SI CSV; timestamp_utc must contain explicit UTC text"
    )
    parser.add_argument("--params", default="{}", help="Explicit canonical SI override JSON object")
    parser.add_argument("--dsn", help="Otherwise OBA_POSTGRES_DSN")
    parser.add_argument(
        "--output", type=Path, help="JSON output; failures never write an assessment"
    )
    parser.add_argument("--conformance", action="store_true")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()
    try:
        if args.list:
            result = {
                "rules": list_rules(),
                "profileOnly": True,
                "streaming": False,
                "engine": "PostgreSQL17",
            }
        elif args.conformance:
            if args.input:
                raise ProfileError(
                    "invalid_arguments", "Conformance cannot accept replacement inputs"
                )
            result = run(args.root, args.rule, args.dsn)
        else:
            if not args.input or not args.rule or len(args.rule) != 1:
                raise ProfileError(
                    "invalid_arguments", "Run requires exactly one --rule and --input"
                )
            clock, columns = read_csv(args.input)
            result = evaluate(
                args.rule[0], clock, columns, json.loads(args.params), root=args.root, dsn=args.dsn
            )
        payload = json.dumps(result, indent=2, allow_nan=False) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            temporary = args.output.with_suffix(args.output.suffix + ".tmp")
            temporary.write_text(payload)
            temporary.replace(args.output)
        else:
            print(payload, end="")
        return 1 if args.conformance and result["passed"] != result["caseCount"] else 0
    except (ProfileError, ValueError, OSError) as error:
        envelope = (
            error.envelope()
            if isinstance(error, ProfileError)
            else {"code": "invalid_input", "message": str(error)}
        )
        print(json.dumps({"error": envelope}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
