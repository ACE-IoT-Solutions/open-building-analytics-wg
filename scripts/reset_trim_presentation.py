"""Literal RESET/TRIM composite presentation; never derive data or expected results."""

import json
from pathlib import Path

from scripts.unitary_figures import diagram

PROFILE = "openfdd-reset-trim-pg17.12-fixed-v1"
IDS = {"openfdd.reset-1": "RESET-1", "openfdd.trim-1": "TRIM-1"}


def member_text(text: str, name: str) -> str:
    """Slice a top-level JSON value without changing numeric spelling or cell kinds."""
    decoder = json.JSONDecoder()
    cursor = text.index("{") + 1
    while True:
        while text[cursor].isspace() or text[cursor] == ",":
            cursor += 1
        if text[cursor] == "}":
            raise ValueError(f"Missing composite member {name}")
        key, end = decoder.raw_decode(text, cursor)
        cursor = end
        while text[cursor].isspace():
            cursor += 1
        if text[cursor] != ":":
            raise ValueError("Invalid composite JSON member")
        cursor += 1
        while text[cursor].isspace():
            cursor += 1
        start = cursor
        _, cursor = decoder.raw_decode(text, cursor)
        if key == name:
            return text[start:cursor]


def composite(path: Path) -> dict:
    text = path.read_text()
    case = json.loads(text)
    if set(case) != {"case_id", "kind", "request", "expected", "authority"}:
        raise ValueError(f"Invalid RESET/TRIM composite: {path}")
    if case["case_id"] != path.parent.name:
        raise ValueError(f"Composite directory identity mismatch: {path}")
    return {
        "case": case,
        "requestJson": member_text(text, "request"),
        "expectedJson": member_text(text, "expected"),
        "caseJson": text,
    }


def catalog_case(path: Path, identifier: str) -> dict:
    literal = composite(path)["case"]
    prefix = f"../vectors/{identifier}/{path.parent.name}/case.json"
    return {
        "id": literal["case_id"],
        "title": literal["case_id"],
        "kind": literal["kind"],
        "basis": literal["authority"],
        "inputFormat": "reset-trim-composite-json-v1",
        "links": {"case": prefix, "input": prefix + "#/request", "expected": prefix + "#/expected"},
    }


def figures(folder: Path) -> list[dict]:
    return [
        {
            "id": name,
            "title": title,
            "source": (folder / f"{name}.mmd").read_text(),
            "graph": diagram((folder / f"{name}.mmd").read_text()),
        }
        for name, title in [
            ("processing", "Own AHU measurements and scope"),
            ("logic", "Literal source gates and comparison"),
            ("timing", "Retrospective holds and confirmation"),
        ]
    ]
