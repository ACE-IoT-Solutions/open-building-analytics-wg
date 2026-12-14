"""Validate independent classifier/stage fixture structure without evaluating a classifier."""

import argparse
import csv
import json
from pathlib import Path
from typing import Any, cast

import jsonschema

ROOT = Path(__file__).resolve().parents[1]


def schema(root: Path, name: str) -> Any:
    definition = json.loads((root / "spec" / name).read_text())
    validator_class = cast(Any, jsonschema.validators.validator_for(definition))
    return validator_class(definition)


def bound_columns(value: Any) -> set[str]:
    """Collect explicit binding column declarations; extra CSV columns are harmless."""
    if not isinstance(value, dict):
        return set()
    result = set()
    for key, item in value.items():
        if (key == "column" or key.endswith("Column")) and isinstance(item, str):
            result.add(item)
        elif isinstance(item, dict):
            result.update(bound_columns(item))
    return result


def validate(root: Path = ROOT) -> tuple[int, list[str]]:
    errors: list[str] = []
    sources = {
        item["id"] for item in json.loads((root / "spec/sources.json").read_text())["sources"]
    }
    binding_validator = schema(root, "operating-state-binding.schema.json")
    count = 0
    for kind, prefix in [("vectors", "classifier"), ("stages", "state-gate")]:
        case_validator = schema(root, f"{prefix}-case.schema.json")
        expected_validator = schema(root, f"{prefix}-expected.schema.json")
        for path in sorted((root / "classifiers/g36-mzvav" / kind).glob("*/case.json")):
            count += 1
            label = str(path.relative_to(root))
            try:
                case = json.loads(path.read_text())
                expected = json.loads((path.parent / "expected.json").read_text())
                with (path.parent / "input.csv").open(newline="") as handle:
                    reader = csv.DictReader(handle)
                    columns = reader.fieldnames or []
                    rows = list(reader)
                case_errors = list(case_validator.iter_errors(case))
                output_errors = list(expected_validator.iter_errors(expected))
                for error in case_errors + output_errors:
                    errors.append(f"{label}: schema: {error.message}")
                if case_errors or output_errors:
                    continue
                if case["id"] != path.parent.name:
                    errors.append(f"{label}: id differs from directory")
                if len(columns) != len(set(columns)) or "timestamp_utc" not in columns:
                    errors.append(f"{label}: duplicate columns or missing timestamp_utc header")
                if any(None in row or any(value is None for value in row.values()) for row in rows):
                    errors.append(f"{label}: ragged CSV row")
                basis = case["basis"]
                references = basis.get("sources", [basis.get("source")])
                if any(source not in sources for source in references):
                    errors.append(f"{label}: unknown basis source")
                if kind == "vectors":
                    invalid = list(binding_validator.iter_errors(case["binding"]))
                    rejection = expected.get("error", {})
                    config_error = rejection.get("code") == "invalid_configuration"
                    if bool(invalid) != config_error:
                        errors.append(
                            f"{label}: binding validity disagrees with configuration oracle"
                        )
                    if "rows" in expected and len(expected["rows"]) != len(rows):
                        errors.append(f"{label}: output row cardinality differs from input")
                    missing = bound_columns(case["binding"]) - set(columns)
                    if missing and rejection.get("code") != "missing_column" and not config_error:
                        errors.append(
                            f"{label}: bound column missing without a missing_column oracle"
                        )
                    if rejection.get("code") == "missing_column" and not missing:
                        errors.append(f"{label}: missing_column oracle has no missing bound column")
                else:
                    raw, confirmed = expected["raw"], expected["confirmed"]
                    arrays = [raw, confirmed, *expected.get("diagnostics", {}).values()]
                    if any(len(values) != len(rows) for values in arrays):
                        errors.append(f"{label}: stage output cardinality differs from input")
                    if any(c is True and r is not True for r, c in zip(raw, confirmed)):
                        errors.append(f"{label}: confirmation true without raw true")
                    summary = expected["summary"]
                    if (
                        not summary["faultSeconds"]
                        <= summary["coveredSeconds"]
                        <= summary["activeSeconds"]
                    ):
                        errors.append(f"{label}: fault/covered/active durations violate ordering")
                    roles = (
                        [case["smoothedRole"]]
                        if "smoothedRole" in case
                        else [item["role"] for item in case["smoothingWindows"]]
                    )
                    if len(roles) != len(set(roles)):
                        errors.append(f"{label}: duplicate independent smoothing roles")
                    required = set(roles + case.get("currentRequiredRoles", [])) | {
                        case["fanProof"]["column"],
                    }
                    if "allowedStates" in case:
                        required.add("operating_state")
                    if not required.issubset(columns):
                        errors.append(f"{label}: undeclared stage input column")
            except (OSError, ValueError, TypeError, KeyError) as error:
                errors.append(f"{label}: {error}")
    if not count:
        errors.append("No independent classifier/stage fixtures found")
    return count, errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    count, errors = validate(parser.parse_args().root)
    print("\n".join(errors) if errors else f"{count} independent classifier/stage fixtures valid")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
