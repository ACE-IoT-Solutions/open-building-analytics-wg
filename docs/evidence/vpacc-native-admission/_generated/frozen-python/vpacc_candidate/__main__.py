"""One request and exact native result envelope per JSONL line."""

import json
import sys

from .admission import POLICY, NumberToken, Refusal
from .evaluate import evaluate_wire


def invalid_constant(value):
    raise ValueError("Non-JSON identifier")


def process(line):
    try:
        request = json.loads(
            line, parse_int=NumberToken, parse_float=NumberToken, parse_constant=invalid_constant
        )
        if not isinstance(request, dict):
            raise ValueError("Request must be an object")
    except (ValueError, TypeError):
        return {"policyId": POLICY, "error": {"code": "invalid_configuration", "path": ""}}
    try:
        return evaluate_wire(
            request.get("ruleId"),
            request.get("frame"),
            request.get("params"),
            vpacc_binding=request.get("vpaccBinding"),
        )
    except Refusal as exc:
        return {"policyId": POLICY, "error": {"code": exc.code, "path": exc.path}}


def main():
    for line in sys.stdin:
        print(json.dumps(process(line), ensure_ascii=False, allow_nan=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
