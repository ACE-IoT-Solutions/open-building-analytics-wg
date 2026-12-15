"""Exact VPACC JSONL adapter: python -m open_building_analytics.vpacc."""

import json
import sys

from .public import evaluate_request


def main() -> None:
    for line in sys.stdin:
        result = evaluate_request(line)
        print(json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
