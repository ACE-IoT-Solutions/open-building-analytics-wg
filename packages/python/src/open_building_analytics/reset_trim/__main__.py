"""One complete response per JSONL request, without external engines."""

import sys

from . import evaluate_request
from .transport import dumps, loads


def main() -> None:
    for line in sys.stdin:
        try:
            request = loads(line)
        except (ValueError, RecursionError):
            response = {"error": {"code": "shape", "path": ""}}
        else:
            response = evaluate_request(request)
        print(dumps(response), flush=True)


if __name__ == "__main__":
    main()
