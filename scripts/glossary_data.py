"""Present the authoritative spec vocabulary; do not create competing definitions."""

import argparse
import hashlib
import json
from pathlib import Path
import re
from typing import TypedDict

ROOT = Path(__file__).resolve().parents[1]
LESSONS = {
    "rule": ["screening", "rule-anatomy"],
    "family": ["six-languages"],
    "variant": ["g36-system", "six-languages"],
    "role": ["data-bindings"],
    "binding": ["data-bindings"],
    "parameter": ["rule-anatomy", "tuning-quality"],
    "gate": ["rule-anatomy"],
    "holdoff": ["time"],
    "confirmation": ["time", "alarm-fatigue"],
    "raw fault": ["rule-anatomy", "alarm-fatigue"],
    "confirmed fault": ["rule-anatomy", "alarm-fatigue"],
    "coverage": ["screening", "time"],
    "status": ["screening"],
    "vector": ["six-languages"],
    "conformance level": ["six-languages"],
}
PLURALS = {"family": "families", "status": "statuses"}


class GlossaryEntry(TypedDict):
    id: str
    term: str
    definition: str
    aliases: list[str]
    lessonIds: list[str]


class GlossaryAuthority(TypedDict):
    path: str
    sha256: str
    commit: str | None
    url: str | None
    sourceId: str


class GlossaryProjection(TypedDict):
    revision: int
    authority: GlossaryAuthority
    entries: list[GlossaryEntry]


def project(root: Path = ROOT) -> GlossaryProjection:
    path = root / "spec/README.md"
    raw = path.read_bytes()
    vocabulary = raw.decode().split("## Vocabulary\n", 1)[1].split("\n## ", 1)[0]
    entries: list[GlossaryEntry] = []
    for line in vocabulary.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 2 or cells[0] in {"Term", "---"}:
            continue
        term, definition = cells
        if term not in LESSONS:
            raise ValueError(f"Unmapped authoritative vocabulary term: {term}")
        aliases = [term]
        if term in {
            "rule",
            "family",
            "variant",
            "role",
            "binding",
            "parameter",
            "gate",
            "status",
            "vector",
            "conformance level",
        }:
            aliases.append(PLURALS.get(term, term + "s"))
        entries.append(
            dict(
                id=term.replace(" ", "-"),
                term=term,
                definition=definition,
                aliases=aliases,
                lessonIds=LESSONS[term],
            )
        )
    if {entry["term"] for entry in entries} != set(LESSONS):
        raise ValueError("Authoritative vocabulary table changed; review the presentation mapping")
    pin = json.loads((root / "web/src/data/glossary-provenance.json").read_text())
    if (
        set(pin) != {"commit", "sha256"}
        or not isinstance(pin["commit"], str)
        or re.fullmatch(r"[0-9a-f]{40}", pin["commit"]) is None
        or pin["sha256"] != hashlib.sha256(raw).hexdigest()
    ):
        raise ValueError("Vocabulary source pin differs; review the source revision and checksum")
    commit = pin["commit"]
    url = (
        f"https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/blob/{commit}/spec/README.md#vocabulary"
        if commit
        else None
    )
    return {
        "revision": 1,
        "authority": {
            "path": "spec/README.md#vocabulary",
            "sha256": hashlib.sha256(raw).hexdigest(),
            "commit": commit,
            "url": url,
            "sourceId": "oba-original",
        },
        "entries": entries,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = ROOT / "web/src/data/glossary.generated.json"
    expected = project()
    if args.check:
        if not path.exists() or json.loads(path.read_text()) != expected:
            raise SystemExit("Glossary projection is stale; run python scripts/glossary_data.py")
    else:
        path.write_text(json.dumps(expected, indent=2) + "\n")
    print(f"Glossary: {len(expected['entries'])} exact authoritative definitions")


if __name__ == "__main__":
    main()
