"""Validate teaching content, source links and native-demo references."""

import json
import math
from pathlib import Path
from typing import Any, cast

import jsonschema

ROOT = Path(__file__).resolve().parents[1]


def figure_errors(figure):
    """Check authored presentation data, never interpret it as fault logic."""
    if not figure:
        return []
    errors = []
    if figure["kind"] == "flow":
        nodes = figure["nodes"]
        ids = [node["id"] for node in nodes]
        positions = [(node["column"], node["lane"]) for node in nodes]
        if len(set(ids)) != len(ids) or len(set(positions)) != len(positions):
            errors.append("flow nodes need unique ids and positions")
        for edge in figure["edges"]:
            if edge["fromId"] not in ids or edge["toId"] not in ids:
                errors.append("flow edge references unknown node")
            elif edge["fromId"] == edge["toId"]:
                errors.append("flow edge cannot reference itself")
    if figure["kind"] == "control-chart":
        chart = figure["chart"]
        values = [chart[key] for key in ("min", "max", "lower", "center", "upper")]
        values += [point["value"] for point in chart["points"]]
        if not all(math.isfinite(value) for value in values):
            errors.append("chart values must be finite")
        elif not math.isfinite(chart["max"] - chart["min"]):
            errors.append("chart axis span must be finite")
        elif not chart["min"] < chart["lower"] <= chart["center"] <= chart["upper"] < chart["max"]:
            errors.append("chart bounds must enclose the ordered band")
        elif any(not chart["min"] <= point["value"] <= chart["max"] for point in chart["points"]):
            errors.append("chart points must lie within the displayed axis")
    return errors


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
            for reference in section.get("sourceRefs", []):
                if reference["id"] not in data["sources"]:
                    errors.append(f"{path.name}: section source not declared: {reference['id']}")
            errors.extend(f"{path.name}: {issue}" for issue in figure_errors(section.get("figure")))
            if section.get("figure", {}).get("kind") == "cusum-hand":
                figure = section["figure"]
                witness = figure["handProvenance"]
                import hashlib

                target = root / witness["path"]
                if hashlib.sha256(target.read_bytes()).hexdigest() != witness["sha256"]:
                    errors.append(f"{path.name}: stale hand-lesson provenance")
                contract = json.loads(target.read_text())
                for key in ("error", "z", "S", "T"):
                    if figure[key] != contract["handExample"][key]:
                        errors.append(f"{path.name}: hand array differs from frozen {key}")
                presets = contract["interactiveChartContract"]["handPresets"]
                if witness["presetIds"] != [item["id"] for item in presets]:
                    errors.append(f"{path.name}: hand preset identities differ")
                for actual, expected in zip(figure["presets"], presets, strict=True):
                    for key in ("id", "hPlus", "raw"):
                        if actual[key] != expected[key]:
                            errors.append(f"{path.name}: hand preset {key} differs")
            if "demo" in section:
                rule_id = section["demo"]["ruleId"]
                card = cards.get(rule_id)
                if not card or not card["implementations"]["rust"]["path"]:
                    errors.append(f"{path.name}: demo has no native implementation: {rule_id}")
        if data["status"] == "pre-native":
            if evidence != {"figure", "workedExample"}:
                errors.append(f"{path.name}: pre-native lesson must use hand evidence, no demo")
            for rule_id in data["unavailableRules"]:
                card = cards.get(rule_id)
                if not card or any(
                    item["path"] is not None or item["status"] != "not_implemented"
                    for item in card["implementations"].values()
                ):
                    errors.append(
                        f"{path.name}: hand-only lesson needs absent capability {rule_id}"
                    )
        elif data["status"] == "native-commissioned-batch":
            if evidence != {"figure", "workedExample"}:
                errors.append(f"{path.name}: commissioned-batch lesson links separate native pages")
            for rule_id in data["nativeRules"]:
                card = cards.get(rule_id)
                if (
                    not card
                    or card.get("pipeline", {}).get("vpacc", {}).get("policyId")
                    != "oba-vpacc-6964-corrected-60s-v1"
                    or any(
                        card["implementations"][lang]["status"] not in {"implemented", "verified"}
                        or not card["implementations"][lang]["path"]
                        for lang in ("python", "rust")
                    )
                ):
                    errors.append(f"{path.name}: missing commissioned native VPACC API {rule_id}")
        elif data["status"] == "native-completed-window":
            if evidence != {"figure", "workedExample"}:
                errors.append(f"{path.name}: completed-window lesson uses separate native pages")
            for rule_id in data["nativeRules"]:
                card = cards.get(rule_id)
                if (
                    not card
                    or "aircx" not in card["pipeline"]
                    or any(
                        card["implementations"][lang]["status"] not in {"implemented", "verified"}
                        or not card["implementations"][lang]["path"]
                        for lang in ("python", "rust")
                    )
                ):
                    errors.append(f"{path.name}: missing completed-window native API {rule_id}")
        elif evidence != {"figure", "workedExample", "demo"}:
            errors.append(f"{path.name}: needs a figure, worked reasoning and live demo")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Lessons: {len(paths)} schema/source/role/demo references valid")


if __name__ == "__main__":
    validate()
