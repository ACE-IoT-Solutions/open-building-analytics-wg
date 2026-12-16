"""python3.13 -m fcu CANONICAL_ID: one raw request per input line."""

import json
import sys
from . import evaluate_request

if len(sys.argv) != 2:
    raise SystemExit("usage: python3.13 -m fcu CANONICAL_ID")
for line in sys.stdin:
    print(
        json.dumps(
            evaluate_request(sys.argv[1], line),
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":"),
        )
    )
