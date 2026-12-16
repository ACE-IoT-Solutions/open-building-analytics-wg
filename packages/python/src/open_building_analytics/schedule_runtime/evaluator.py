#!/usr/bin/env python3
"""Private PG17.12 source profile JSONL entry point; stdout contains responses only."""

from decimal import localcontext
from typing import Any

from . import schedules
from . import short_cycle
from .ingress import PROFILE, Refusal, admit, decode
from .pg_floatops import ExecutionRangeError


def _run(line):
    request: Any = None
    try:
        request = decode(line)
        times, columns, params = admit(request)
        if request["ruleId"] == "SHORT-CYCLE":
            result = short_cycle.evaluate(times, columns, params)
        else:
            result = schedules.evaluate(request["ruleId"], times, columns, params)
        summary, raw, conf, held, counted = result
        return {
            "profile": PROFILE,
            "ruleId": request["ruleId"],
            "equipmentId": request["equipment"]["id"],
            "summary": summary,
            "trace": {
                "timestampUtc": request["timestampsUtc"],
                "raw": raw,
                "confirmed": conf,
                "heldSeconds": [float(v) for v in held],
                "countedSeconds": [float(v) for v in counted],
            },
        }
    except ExecutionRangeError:
        return {
            "profile": PROFILE,
            "ruleId": request["ruleId"],
            "error": {
                "kind": "source_execution",
                "path": "",
                "message": "Source execution failed.",
            },
        }
    except Refusal as exc:
        rule = request.get("ruleId") if isinstance(request, dict) else None
        return {
            "profile": PROFILE,
            "ruleId": rule if isinstance(rule, str) else None,
            "error": exc.error,
        }


def run(line):
    with localcontext() as context:
        context.prec = 100
        return _run(line)
