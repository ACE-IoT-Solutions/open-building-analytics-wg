"""Explicit installed backend route. File/DSN access is after selected physical availability."""

import argparse
from contextlib import nullcontext
import json
from pathlib import Path

from . import api, metadata
from .errors import Refusal


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rule", required=True)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--request", required=True)
    parser.add_argument("--dsn")
    parser.add_argument("--diagnostics-out")
    args = parser.parse_args()
    try:
        metadata.preflight(args.rule, args.profile)
    except Refusal as error:
        print(json.dumps(error.envelope(), allow_nan=False, ensure_ascii=True))
        return
    from .diagnostics import capture

    context = capture(Path(args.diagnostics_out)) if args.diagnostics_out else nullcontext()
    with context:
        raw = Path(args.request).read_bytes()
        result = api.evaluate_json(args.rule, raw, profile=args.profile, dsn=args.dsn)
        print(json.dumps(result, allow_nan=False, ensure_ascii=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
