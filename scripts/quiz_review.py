"""Validate and render review-only questions; never collect or grade learner attempts."""

import argparse
import csv
import io
import json
from pathlib import Path
from typing import Any, cast

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR_CLASS = cast(Any, Draft202012Validator)


def load_bank(root=ROOT):
    directory = root / "web/src/data"
    manifest = json.loads((directory / "quiz-bank.json").read_text())
    schema = json.loads((root / "contracts/quiz-bank.schema.json").read_text())
    errors = list(VALIDATOR_CLASS(schema["$defs"]["manifest"]).iter_errors(manifest))
    if errors:
        raise ValueError("Invalid quiz bank manifest: " + errors[0].message)
    names = manifest.pop("questionFiles")
    questions = []
    for name in names:
        module = json.loads((directory / name).read_text())
        if not isinstance(module, list):
            raise ValueError("Question module must be an array: " + name)
        questions.extend(module)
    return {**manifest, "questions": questions}


def validate_bank(bank, root=ROOT):
    schema = json.loads((root / "contracts/quiz-bank.schema.json").read_text())
    errors = [error.message for error in VALIDATOR_CLASS(schema).iter_errors(bank)]
    if errors:
        return errors
    sources = {
        source["id"] for source in json.loads((root / "spec/sources.json").read_text())["sources"]
    }
    lessons = {
        lesson["id"]: lesson
        for path in (root / "web/src/data/lessons").glob("*.json")
        for lesson in [json.loads(path.read_text())]
    }
    ids, coverage = set(), {id: 0 for id in bank["coverageLessonIds"]}
    for id in coverage:
        if id not in lessons:
            errors.append(f"{id}: covered lesson is missing")
    for question in bank["questions"]:
        id = question["id"]
        if id in ids:
            errors.append(f"Duplicate question id: {id}")
        ids.add(id)
        lesson = lessons.get(question["lessonId"])
        if not lesson:
            errors.append(f"{id}: unknown lesson")
        else:
            if lesson["id"] in coverage:
                coverage[lesson["id"]] += 1
            if question["sectionId"] not in {section["id"] for section in lesson["sections"]}:
                errors.append(f"{id}: section does not belong to lesson")
        if question["topic"] != question["lessonId"]:
            errors.append(f"{id}: topic differs from lesson")
        for reference in question["sources"]:
            if reference["id"] not in sources:
                errors.append(f"{id}: unknown source {reference['id']}")
            elif lesson and reference["id"] not in lesson["sources"]:
                errors.append(f"{id}: source not declared by linked lesson")
    for id, count in coverage.items():
        if count < 2:
            errors.append(f"{id}: needs at least two authored review questions")
    return errors


def render(bank):
    lines = [
        "# Static question review",
        "",
        f"Bank {bank['bankVersion']} · schema {bank['schemaVersion']} · {len(bank['questions'])} questions",
        "",
        "Original CC BY 4.0 review material. Keys and rationales are for editorial review; no learner results, scoring flow, receiver or analytics are implemented.",
        "",
        "Meaningful question changes increment its revision; a changed bank increments bankVersion. Authored status is not an independent review claim.",
        "",
        "The owner has deferred quiz expansion. Required coverage remains the existing fourteen lesson IDs declared in coverageLessonIds; newly registered lessons do not acquire quiz obligations. All existing questions and references remain validated.",
        "",
        "| ID / revision | Lesson section | Key | Status |",
        "|---|---|---|---|",
    ]
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(
        [
            "bankVersion",
            "id",
            "revision",
            "status",
            "lessonId",
            "sectionId",
            "prompt",
            "A",
            "B",
            "C",
            "D",
            "key",
            "explanation",
            "sources",
        ]
    )
    for q in bank["questions"]:
        key = "ABCD"[q["correctIndex"]]
        lines.append(
            f"| {q['id']} / {q['revision']} | {q['lessonId']} / {q['sectionId']} | {key} | {q['status']} |"
        )
        writer.writerow(
            [
                bank["bankVersion"],
                q["id"],
                q["revision"],
                q["status"],
                q["lessonId"],
                q["sectionId"],
                q["prompt"],
                *q["choices"],
                key,
                q["explanation"],
                "; ".join(f"{s['id']}: {s['locator']}" for s in q["sources"]),
            ]
        )
    for q in bank["questions"]:
        lines += ["", f"## {q['id']} · revision {q['revision']}", "", q["prompt"], ""]
        lines += [
            f"{letter}. {choice}" for letter, choice in zip("ABCD", q["choices"], strict=True)
        ]
        lines += [
            "",
            f"Key: {'ABCD'[q['correctIndex']]}. {q['explanation']}",
            "",
            f"Lesson: [{q['lessonId']} / {q['sectionId']}](../web/src/data/lessons/{q['lessonId']}.json).",
            "Sources: " + "; ".join(f"{s['id']} — {s['locator']}" for s in q["sources"]) + ".",
        ]
    return {
        "docs/quiz-review.md": "\n".join(lines) + "\n",
        "docs/quiz-review.csv": output.getvalue(),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        bank = load_bank(args.root)
    except (ValueError, OSError) as error:
        raise SystemExit(str(error)) from error
    errors = validate_bank(bank, args.root)
    if errors:
        raise SystemExit("\n".join(errors))
    outputs = render(bank)
    if args.check:
        stale = [
            name
            for name, text in outputs.items()
            if not (args.root / name).exists() or (args.root / name).read_text() != text
        ]
        if stale:
            raise SystemExit("Stale quiz review artifact: " + ", ".join(stale))
    else:
        for name, text in outputs.items():
            path = args.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
    print(f"Static quiz review: {len(bank['questions'])} source/lesson/schema references valid")


if __name__ == "__main__":
    main()
