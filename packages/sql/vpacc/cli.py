"""Installed backend-explicit batch CLI; public availability precedes user file access."""

import argparse
import json
import sys
from pathlib import Path

from . import api, common, metadata
from .codec import loads
from .errors import Refusal


def main(argv=None):
    parser = argparse.ArgumentParser(description="Educational commissioned VPACC SQL screening")
    parser.add_argument("--rule", required=True)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--dsn")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--json", type=Path)
    mode.add_argument("--csv", type=Path)
    parser.add_argument("--binding", type=Path)
    parser.add_argument("--params", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    try:
        backend = metadata.preflight(args.rule, args.profile)
        if args.out is not None and args.out.exists():
            raise FileExistsError("Refusing an existing output: " + str(args.out))
        if args.json is not None:
            body = api.evaluate_json(
                args.rule, args.json.read_bytes(), profile=args.profile, dsn=args.dsn
            )
        else:
            if args.binding is None:
                raise Refusal("invalid_configuration", "/vpaccBinding")
            params = loads(args.params.read_bytes()) if args.params is not None else None
            common.parameters(params, lexical=True)
            binding = loads(args.binding.read_bytes())
            body = api._csv(
                args.rule, args.csv.read_bytes(), params, binding, backend, args.dsn, True
            )
        status = 2 if "error" in body else 0
    except Refusal as error:
        body, status = error.envelope(), 2
    except (NotImplementedError, OSError) as error:
        print(str(error), file=sys.stderr)
        return 3
    raw = json.dumps(body, ensure_ascii=True, allow_nan=False) + "\n"
    # Save the whole first native envelope even if a later exclusive file write fails.
    sys.stdout.write(raw)
    sys.stdout.flush()
    if args.out is not None:
        try:
            with args.out.open("x") as stream:
                stream.write(raw)
                stream.flush()
        except OSError as error:
            print(str(error), file=sys.stderr)
            return 3
    return status


if __name__ == "__main__":
    raise SystemExit(main())
