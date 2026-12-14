"""Validate teaching content, source links and native-demo references."""

import json
from pathlib import Path
from typing import Any, cast

import jsonschema

ROOT = Path(__file__).resolve().parents[1]


def validate(root=ROOT):
    schema = json.loads((root / "contracts/lesson.schema.json").read_text())
    validator_class = cast(Any, jsonschema.validators.validator_for(schema))
    validator = validator_class(schema)
    sources = {
        item["id"] for item in json.loads((root / "spec/sources.json").read_text())["sources"]
    }
    roles = {
        item["name"]
        for item in json.loads((root / "spec/roles/oba-roles.json").read_text())["roles"]
    }
    cards = {
        card["id"]: card
        for path in (root / "rules").rglob("card.yaml")
        for card in [json.loads(path.read_text())]
    }
    errors, ids, sections = [], set(), set()
    paths = sorted((root / "web/src/data/lessons").glob("*.json"))
    for path in paths:
        data = json.loads(path.read_text())
        issues = list(validator.iter_errors(data))
        errors.extend(f"{path.name}: {issue.message}" for issue in issues)
        if issues:
            continue
        if data["id"] in ids or data["id"] != path.stem:
            errors.append(f"{path.name}: duplicate id or filename mismatch")
        ids.add(data["id"])
        for source in data["sources"]:
            if source not in sources:
                errors.append(f"{path.name}: unknown source {source}")
        evidence = set()
        for section in data["sections"]:
            if section["id"] in sections:
                errors.append(f"{path.name}: duplicate section {section['id']}")
            sections.add(section["id"])
            evidence.update(set(section) & {"figure", "workedExample", "demo"})
            for role in section.get("figure", {}).get("roles", []):
                if role not in roles:
                    errors.append(f"{path.name}: unknown figure role {role}")
            if "demo" in section:
                rule_id = section["demo"]["ruleId"]
                card = cards.get(rule_id)
                if not card or not card["implementations"]["rust"]["path"]:
                    errors.append(f"{path.name}: demo has no native implementation: {rule_id}")
        if evidence != {"figure", "workedExample", "demo"}:
            errors.append(f"{path.name}: needs a figure, worked reasoning and live demo")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Lessons: {len(paths)} schema/source/role/demo references valid")


if __name__ == "__main__":
    validate()
