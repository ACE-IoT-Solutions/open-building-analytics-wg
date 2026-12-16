"""python3.13 -m szvav CANONICAL_ID: one raw request per input line."""

import json
import sys
from . import evaluate_request
from .public import ensure_available, UnitarySZVAVError

if len(sys.argv) != 2:
    raise SystemExit("usage: python3.13 -m szvav CANONICAL_ID")
try:
    ensure_available(sys.argv[1])
except UnitarySZVAVError as error:
    print(json.dumps(error.envelope()), file=sys.stderr)
    raise SystemExit(1)
for line in sys.stdin:
    print(
        json.dumps(
            evaluate_request(sys.argv[1], line),
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":"),
        )
    )
