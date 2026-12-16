"""Exact JSONL requests selected by an explicit canonical rule argument."""

import argparse
import json
import sys

from .public import evaluate_request

parser = argparse.ArgumentParser()
parser.add_argument("--rule", required=True)
args = parser.parse_args()
for line in sys.stdin:
    print(json.dumps(evaluate_request(args.rule, line), allow_nan=False), flush=True)
