"""Local unpublished SQL transport CLI; availability precedes request file/DSN access."""

import argparse
import json
from pathlib import Path
import sys
from .api import evaluate
from .binding import PROFILE, ScreeningSQLError, available


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True)
    parser.add_argument("--request", type=Path)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--dsn")
    parser.add_argument("--engine", default="postgres")
    args = parser.parse_args()
    try:
        available(args.rule, args.root)
        if args.engine != "postgres":
            raise ScreeningSQLError("unsupported_engine", "Fixed screens require PostgreSQL17")
        text = args.request.read_text() if args.request else sys.stdin.read()
        request = json.loads(text)
        result = evaluate(
            args.rule,
            request["timestampsUtc"],
            request["columns"],
            request.get("parameters"),
            screening_binding=request.get("screeningBinding"),
            root=args.root,
            dsn=args.dsn,
            engine=args.engine,
        )
        print(json.dumps(result, allow_nan=False))
        return 0
    except ScreeningSQLError as error:
        print(json.dumps(dict(profileId=PROFILE, error=error.envelope())), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
