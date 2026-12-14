"""Compiled native Source API; keep original microsecond clocks and numeric JSON intact."""

import argparse
import json
from pathlib import Path
import sys
from typing import Any

from packages.axon.harness.run import execute_script
from packages.axon.harness.source_transport import (
    ROOT,
    PACKAGE,
    SourceError,
    csv_input,
    literal,
    parse_native,
    registry,
)

EXECUTING_API = Path(__file__).resolve()


def verify_executing_api() -> None:
    if EXECUTING_API.read_bytes() != (PACKAGE / "harness/source_api.py").read_bytes():
        raise SourceError(
            "invalid_runtime", "Executing Source API differs from selected runtime source"
        )


def source_rule_ids() -> set[str]:
    return {record["cardId"] for record in registry()["rules"]}


def require_batch(streaming: bool) -> None:
    if streaming is not False:
        raise SourceError(
            "unsupported_streaming", "Retrospective Source profiles are batch-only", "/streaming"
        )


def selected_card(repository: Path, rule_id: str) -> dict[str, Any]:
    found = []
    for path in (repository / "rules").rglob("card.yaml"):
        card = json.loads(path.read_text())
        if card["id"] == rule_id:
            found.append(card)
    if len(found) != 1:
        raise SourceError("not_implemented", "Source selector is unknown or ambiguous", "/ruleId")
    card = found[0]
    implementations = card.get("implementations")
    implementation = implementations.get("axon") if isinstance(implementations, dict) else None
    status = implementation.get("status") if isinstance(implementation, dict) else None
    if not isinstance(status, str) or status not in {"implemented", "verified"}:
        raise SourceError("not_implemented", "Source Axon capability is absent", "/ruleId")
    if rule_id not in source_rule_ids():
        raise SourceError("not_implemented", "No registered Source kernel", "/ruleId")
    return card


def validated_pairs(result: Any, count: int) -> list[list[dict[str, Any]]]:
    if not isinstance(result, list) or len(result) != count:
        raise SourceError("invalid_runtime", "Incomplete compiled Source batch")
    pairs = []
    for index, record in enumerate(result):
        if (
            not isinstance(record, dict)
            or set(record) != {"index", "default", "captured"}
            or type(record["index"]) not in (int, float)
            or record["index"] != index
            or not isinstance(record["default"], dict)
            or not isinstance(record["captured"], dict)
        ):
            raise SourceError("invalid_runtime", "Malformed or reordered compiled Source batch")
        pairs.append([record["default"], record["captured"]])
    return pairs


def execute_cards(
    requests: list[dict[str, Any]],
    repository: Path,
    *,
    isolated_inputs: bool = False,
) -> list[list[dict[str, Any]]]:
    """Internal batch transport. Each returned pair is actual default and actual captured output."""
    verify_executing_api()
    script = "requests: " + literal(requests) + "\n"
    script += 'outputs: requests.map((r,i) => {index:i, "default":obaSourceEvaluate(r["card"],r["input"],r["params"]),captured:obaSourceEvaluateWithDiagnostics(r["card"],r["input"],r["params"])})\n'
    script += 'echo("OBA_BEGIN"); echo(obaSourceJson(outputs)); echo("OBA_END")\n'
    stdout = execute_script(
        script,
        label="source-batch",
        library=True,
        repository=repository,
        isolated_inputs=isolated_inputs,
        output_error_parser=parse_native,
    )
    return validated_pairs(parse_native(stdout), len(requests))


def evaluate(
    repository: Path,
    rule_id: str,
    data: dict[str, Any],
    overrides: dict[str, Any] | None = None,
    *,
    capture: bool = False,
    streaming: bool = False,
) -> dict[str, Any]:
    card = selected_card(repository, rule_id)
    require_batch(streaming)
    pair = execute_cards([{"card": card, "input": data, "params": overrides}], repository)[0]
    return pair[1 if capture else 0]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--rule", required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--csv", action="store_true")
    parser.add_argument("--params", default="{}")
    parser.add_argument("--capture", action="store_true")
    parser.add_argument("--streaming", action="store_true")
    args = parser.parse_args()
    try:
        verify_executing_api()
        repository = args.root.resolve()
        selected_card(repository, args.rule)
        require_batch(args.streaming)
        data = csv_input(args.input) if args.csv else json.loads(args.input.read_text())
        output = evaluate(
            repository, args.rule, data, json.loads(args.params), capture=args.capture
        )
        print(json.dumps(output, allow_nan=False))
        return 0
    except SourceError as error:
        print(json.dumps({"error": error.envelope()}), file=sys.stderr)
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as error:
        print(
            json.dumps({"error": {"code": "invalid_runtime_or_inputs", "message": str(error)}}),
            file=sys.stderr,
        )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
