"""Default-root APAR batch facade; every scientific operation runs in native Axon."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

from packages.axon.harness.apar_api import (
    APARError,
    complete,
    evaluate_apar,
    evaluate_apar_csv,
    invoke,
    preflight_config,
)
from packages.axon.harness.run import ROOT

EXECUTING_API = Path(__file__).resolve()


def _verify_executing_api():
    try:
        matches = EXECUTING_API.read_bytes() == (ROOT / "packages/axon/apar.py").read_bytes()
    except OSError as error:
        raise APARError(
            "invalid_runtime", "", "Current APAR facade source is unavailable"
        ) from error
    if not matches:
        raise APARError("invalid_runtime", "", "Executing APAR facade differs from selected source")


def evaluate(rule_id, data, params=None, *, apar_binding, streaming=False):
    """Explicit finite binary64-second coordinates; not the canonical history-grid API."""
    _verify_executing_api()
    return evaluate_apar(
        ROOT, rule_id, data, params, apar_binding=apar_binding, streaming=streaming
    )


def _exact(rule_id, data, params, apar_binding, streaming, function):
    _verify_executing_api()
    config = preflight_config(ROOT, rule_id, params, apar_binding, streaming)
    return complete(invoke(ROOT, function, {**config, "input": data}))


def evaluate_utc(rule_id, data, params=None, *, apar_binding, streaming=False):
    """Original ASCII UTC tokens; exact order/cadence precede binary64 projection."""
    return _exact(rule_id, data, params, apar_binding, streaming, "obaAparEvaluateUtc")


def evaluate_nanoseconds(rule_id, data, params=None, *, apar_binding, streaming=False):
    """Signed-i128 nanosecond strings; no calendar or microsecond narrowing."""
    return _exact(rule_id, data, params, apar_binding, streaming, "obaAparEvaluateNanoseconds")


def evaluate_csv(rule_id, input_path, binding_path, params_path=None, *, streaming=False):
    """Availability first, native configuration before CSV; no input-only override."""
    _verify_executing_api()
    return evaluate_apar_csv(
        ROOT, rule_id, input_path, params_path, binding_path, streaming=streaming
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--apar-binding", type=Path, required=True)
    parser.add_argument("--params", type=Path)
    parser.add_argument("--streaming", action="store_true")
    args = parser.parse_args()
    try:
        result = evaluate_csv(
            args.rule, args.input, args.apar_binding, args.params, streaming=args.streaming
        )
        print(json.dumps(result, allow_nan=False))
        return 0
    except APARError as error:
        body = error.envelope()
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        RuntimeError,
        subprocess.SubprocessError,
    ) as error:
        body = {"code": "invalid_runtime_or_inputs", "path": "", "message": str(error)}
    print(json.dumps({"error": body}), file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
