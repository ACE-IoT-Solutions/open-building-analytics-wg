"""Descriptive lesson-copy audit; no automated originality or editorial approval claim."""

import argparse
import hashlib
import json
from pathlib import Path
import re
from typing import Any, TypedDict, cast

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
NEGATION = re.compile(
    r"\b(?:not|no|never|without|cannot|can't|don't|doesn't|isn't|aren't|won't)\b", re.IGNORECASE
)
SENTENCE_SPLIT = r"(?<=[.!?])\s+"
VALIDATOR_CLASS = cast(Any, Draft202012Validator)


class Ending(TypedDict):
    sectionId: str
    lastParagraph: str
    hasNegation: bool


class ToneDocument(TypedDict):
    id: str
    status: str
    sha256: str
    sentences: int
    sentencesWithNegation: int
    negativeSentences: list[dict[str, str]]
    sectionEndings: list[Ending]


class ToneTotals(TypedDict):
    lessons: int
    sentences: int
    sentencesWithNegation: int
    fractionWithNegation: float | None


class ToneAudit(TypedDict):
    schemaVersion: int
    scope: str
    sentenceSplit: str
    negationRegex: str
    fields: list[str]
    documents: list[ToneDocument]
    totals: ToneTotals


def audit(root=ROOT) -> ToneAudit:
    schema = json.loads((root / "contracts/lesson.schema.json").read_text())
    validator = VALIDATOR_CLASS(schema)
    paths = sorted((root / "web/src/data/lessons").glob("*.json"))
    if not paths:
        raise ValueError("No authored lessons to audit")
    documents: list[ToneDocument] = []
    ids = set()
    for path in paths:
        data = json.loads(path.read_text())
        issues = list(validator.iter_errors(data))
        if issues:
            raise ValueError(f"{path.name}: malformed lesson: {issues[0].message}")
        if data["id"] in ids or path.stem != data["id"]:
            raise ValueError(f"{path.name}: duplicate id or filename mismatch")
        ids.add(data["id"])
        sentences: list[str] = []
        negative: list[dict[str, str]] = []
        endings: list[Ending] = []
        for section in data["sections"]:
            for paragraph in section["body"]:
                for sentence in filter(None, re.split(SENTENCE_SPLIT, paragraph)):
                    sentences.append(sentence)
                    if NEGATION.search(sentence):
                        negative.append({"sectionId": section["id"], "text": sentence})
            last = section["body"][-1]
            endings.append(
                {
                    "sectionId": section["id"],
                    "lastParagraph": last,
                    "hasNegation": bool(NEGATION.search(last)),
                }
            )
        documents.append(
            {
                "id": data["id"],
                "status": data["status"],
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "sentences": len(sentences),
                "sentencesWithNegation": len(negative),
                "negativeSentences": negative,
                "sectionEndings": endings,
            }
        )
    total = sum(document["sentences"] for document in documents)
    negative_count = sum(document["sentencesWithNegation"] for document in documents)
    return {
        "schemaVersion": 1,
        "scope": "Descriptive body-sentence and section-ending audit, adapted from the pinned sibling approach. No ratio is an editorial pass/fail threshold; original prose and tone need scoped review.",
        "sentenceSplit": SENTENCE_SPLIT,
        "negationRegex": NEGATION.pattern,
        "fields": ["sections[].body[]"],
        "documents": documents,
        "totals": {
            "lessons": len(paths),
            "sentences": total,
            "sentencesWithNegation": negative_count,
            "fractionWithNegation": negative_count / total if total else None,
        },
    }


def encode(result: ToneAudit) -> str:
    # One record per line keeps the generated audit navigable as the catalog grows.
    header = {key: value for key, value in result.items() if key != "documents"}
    text = json.dumps(header, indent=2).rstrip()[:-1].rstrip() + ',\n  "documents": [\n'
    return (
        text
        + ",\n".join("    " + json.dumps(item, ensure_ascii=False) for item in result["documents"])
        + "\n  ]\n}\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        result = audit(args.root)
        value = encode(result)
        path = args.out or args.root / "docs/review/learning-tone.json"
        if args.check:
            if not path.exists() or path.read_text() != value:
                raise ValueError("Stale learning tone artifact")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(value)
    except (ValueError, OSError, KeyError, TypeError) as error:
        raise SystemExit(str(error)) from error
    totals = result["totals"]
    print(
        f"Descriptive lesson tone: {totals['sentencesWithNegation']}/{totals['sentences']} sentences contain negation; editorial judgment remains manual"
    )


if __name__ == "__main__":
    main()
