"""Read JSON cards with JSON numeric semantics, retaining YAML compatibility."""

import json
from pathlib import Path
from typing import Any

import yaml


def read_card(path: Path) -> Any:
    text = path.read_text()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return yaml.safe_load(text)
