"""Explicit backend CLI; output first bytes are never comparison projections."""

import argparse
import json
from pathlib import Path
import sys

from ..source_transport.diagnostics import capture
from .api import evaluate_json


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rule", required=True)
    parser.add_argument("--backend", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--dsn")
    parser.add_argument("--diagnostics-out", type=Path)
    args = parser.parse_args()
    # Availability precedes opening the user path. Actual bytes are read only after gate.
    from . import metadata

    try:
        metadata.preflight(args.rule, args.backend)
    except metadata.Refusal as error:
        body = {"error": {"code": error.code, "path": error.path}}
    else:
        payload = Path(args.input).read_bytes()
        if args.diagnostics_out:
            with capture(args.diagnostics_out):
                body = evaluate_json(args.rule, payload, backend=args.backend, dsn=args.dsn)
        else:
            body = evaluate_json(args.rule, payload, backend=args.backend, dsn=args.dsn)
    sys.stdout.write(json.dumps(body, ensure_ascii=True, allow_nan=False, separators=(",", ":")))
    sys.stdout.write("\n")
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
