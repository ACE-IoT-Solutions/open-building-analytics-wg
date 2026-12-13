"""Load canonical rule-card metadata without duplicating defaults."""

import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict


class RuleCard(BaseModel):
    model_config = ConfigDict(extra="allow")
    id: str
    family: str
    title: str
    revision: int
    specVersion: str
    parameters: list[dict]
    roles: dict


def repository_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "spec/VERSION").exists():
            return parent
    raise FileNotFoundError("source checkout not found; packaged cards unavailable")


def card_paths() -> list[Path]:
    bundled = Path(__file__).parent / "data"
    root = bundled if bundled.exists() else repository_root() / "rules"
    return sorted(root.rglob("card.yaml"))


def list_rules() -> list[str]:
    return sorted(json.loads(path.read_text())["id"] for path in card_paths())


def describe(rule_id: str) -> dict:
    for path in card_paths():
        card = json.loads(path.read_text())
        if card["id"] == rule_id:
            RuleCard.model_validate(card)
            return card
    raise KeyError(f"unknown rule: {rule_id}")
