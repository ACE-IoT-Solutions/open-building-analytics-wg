"""Explicit backend batch CLI; output is the complete native result graph."""

import argparse
import json
import sys
from pathlib import Path

from . import api, metadata


def main():
    parser = argparse.ArgumentParser(description="Educational native SQL AIRCx screening")
    parser.add_argument("--condition", required=True)
    parser.add_argument("--backend", required=True, choices=("postgres", "duckdb"))
    parser.add_argument("--dsn")
    parser.add_argument("--request", required=True, type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    # This separate first gate precedes opening any user input/output path.
    metadata.preflight(args.condition, args.backend)
    if args.out is not None and args.out.exists():
        raise FileExistsError(args.out)
    result = api.evaluate_json(
        args.condition, args.request.read_bytes(), backend=args.backend, dsn=args.dsn
    )
    text = json.dumps(result, ensure_ascii=True, allow_nan=False) + "\n"
    if args.out is None:
        sys.stdout.write(text)
    else:
        with args.out.open("x") as stream:
            stream.write(text)


if __name__ == "__main__":
    main()
