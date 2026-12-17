"""Exact registered primary-CW metadata and literal validation, no evaluator imports."""

from pathlib import Path
import jsonschema
from conformance.condenser_water_protocol import KINDS, RULES, membership
from scripts.minimum_oa.validate import checked, loads, validator


def validate_card(path: Path, root: Path) -> list[str]:
    try:
        manifest, _ = membership(root)
        value = loads(path.read_bytes())
        rule = value.get("id")
        if rule not in RULES:
            raise ValueError("Unknown CW primary card identity")
        expected = root / "rules/openfdd" / rule.removeprefix("openfdd.") / "card.yaml"
        if path.resolve() != expected.resolve():
            raise ValueError("CW primary card path/identity differs")
        cases = [row for row in manifest["cases"] if row["ruleId"] == rule]
        if len(cases) != 7 or {row["kind"] for row in cases} != KINDS:
            raise ValueError("CW primary requires its complete seven-kind subset")
        validators = {
            kind: validator("cw-primary/v1/" + kind + ".schema.json", root)
            for kind in ("case", "request", "response")
        }
        for row in cases:
            for key, schema in (("case", "case"), ("request", "request"), ("expected", "response")):
                validators[schema].validate(checked(root, row[key]))
        return []
    except (ValueError, OSError, KeyError, TypeError, jsonschema.ValidationError) as error:
        return [str(error)]
