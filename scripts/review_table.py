"""Render recorded rule-review evidence; never decide or promote review status."""

import argparse
import csv
from datetime import date
import fnmatch
import hashlib
import html
import io
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[1]
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", re.ASCII)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def reviewer_kind(record):
    # Preserve an explicitly named agent as an agent; never infer a human identity.
    return (
        "explicit agent record"
        if record["name"].startswith("Codex agent ")
        else "identity kind not asserted"
    )


def load(root=ROOT, require_named=None):
    source_file = root / "spec/sources.json"
    sources = json.loads(source_file.read_text())["sources"]
    if not isinstance(sources, list) or any(
        not isinstance(s, dict) or not text(s.get("id")) for s in sources
    ):
        raise ValueError("Source register needs an array of named records")
    register = {source["id"]: source for source in sources}
    if len(register) != len(sources):
        raise ValueError("Duplicate source id")
    records, ids, matched = [], set(), False
    for path in sorted((root / "rules").rglob("card.yaml")):
        card = yaml.safe_load(path.read_text())
        if not isinstance(card, dict) or not text(card.get("id")):
            raise ValueError(f"{path}: missing card id")
        id = card["id"]
        if id in ids:
            raise ValueError(f"Duplicate card id: {id}")
        ids.add(id)
        if card.get("status") not in {"draft", "reviewed", "verified"}:
            raise ValueError(f"{id}: unknown card status")
        if type(card.get("revision")) is not int or card["revision"] < 1:
            raise ValueError(f"{id}: invalid revision")
        for field in ("title", "whyItMatters", "licenceNote"):
            if not text(card.get(field)):
                raise ValueError(f"{id}: missing {field}")
        if not isinstance(card.get("math"), dict) or not text(card["math"].get("latex")):
            raise ValueError(f"{id}: missing math.latex")
        if not isinstance(card.get("reviewers"), list):
            raise ValueError(f"{id}: reviewers must be an array")
        for reviewer in card["reviewers"]:
            if not isinstance(reviewer, dict) or any(
                not text(reviewer.get(k)) for k in ("name", "date", "scope")
            ):
                raise ValueError(f"{id}: reviewer needs name, date and recorded scope")
            if not DATE.fullmatch(reviewer["date"]):
                raise ValueError(f"{id}: reviewer date must be YYYY-MM-DD")
            date.fromisoformat(reviewer["date"])
        required = bool(require_named and fnmatch.fnmatchcase(id, require_named))
        matched |= required
        if (required or card["status"] in {"reviewed", "verified"}) and not card["reviewers"]:
            raise ValueError(f"{id}: named reviewer is not recorded")
        json.dumps(card, allow_nan=False)
        refs = card.get("sources")
        if not isinstance(refs, list) or not refs:
            raise ValueError(f"{id}: source references must be a nonempty array")
        for ref in refs:
            if not isinstance(ref, dict) or any(
                not text(ref.get(k)) for k in ("id", "locator", "basis")
            ):
                raise ValueError(f"{id}: source reference needs id, locator and basis")
            if ref["id"] not in register:
                raise ValueError(f"{id}: unknown source {ref['id']}")
        for parameter in card.get("parameters", []):
            if not isinstance(parameter, dict) or any(
                k not in parameter
                for k in ("name", "unit", "default", "min", "max", "defaultSource")
            ):
                raise ValueError(f"{id}: malformed parameter metadata")
            if parameter["defaultSource"] not in register:
                raise ValueError(f"{id}: unknown parameter default source")
        if not isinstance(card.get("roles"), dict) or any(
            not isinstance(card["roles"].get(k), list) for k in ("required", "optional")
        ):
            raise ValueError(f"{id}: malformed role declarations")
        for role in card["roles"]["required"] + card["roles"]["optional"]:
            if not isinstance(role, dict) or any(
                not text(role.get(k)) for k in ("name", "unit", "quantityKind")
            ):
                raise ValueError(f"{id}: malformed role metadata")
        records.append(
            {
                "card": card,
                "path": path.relative_to(root).as_posix(),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
        )
    if not records:
        raise ValueError("No catalog cards")
    if require_named and not matched:
        raise ValueError("Named-review selector matches no card")
    return records, register, hashlib.sha256(source_file.read_bytes()).hexdigest()


def source_status(records, register, register_sha):
    return {
        "schemaVersion": 1,
        "scope": "Recorded register status and card review records; retrieval is not content review, and this tool changes no status.",
        "sourceRegisterSha256": register_sha,
        "sources": [
            {
                "id": id,
                "status": source.get("status", "unrecorded"),
                "pinKind": source.get("pinKind"),
                "sha256": source.get("sha256"),
                "referencedBy": sorted(
                    row["card"]["id"]
                    for row in records
                    if any(ref["id"] == id for ref in row["card"]["sources"])
                ),
            }
            for id, source in sorted(register.items())
        ],
        "cards": [
            {
                "id": row["card"]["id"],
                "status": row["card"]["status"],
                "cardSha256": row["sha256"],
                "reviewers": [
                    {**reviewer, "recordKind": reviewer_kind(reviewer)}
                    for reviewer in row["card"]["reviewers"]
                ],
            }
            for row in records
        ],
    }


def encode_status(status):
    header = {key: value for key, value in status.items() if key not in {"sources", "cards"}}
    value = json.dumps(header, indent=2).rstrip()[:-1].rstrip()
    for field in ("sources", "cards"):
        value += ",\n  " + json.dumps(field) + ": [\n"
        value += ",\n".join("    " + json.dumps(row, ensure_ascii=False) for row in status[field])
        value += "\n  ]"
    return value + "\n}\n"


def render(records, register, register_sha, style):
    def esc(value: object) -> str:
        return html.escape(str(value))

    rows: list[str] = []
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(
        [
            "id",
            "revision",
            "status",
            "title",
            "latex",
            "symbols",
            "roles",
            "parameters",
            "applicability",
            "pipeline",
            "reviewers",
            "sources",
            "licenceNote",
            "cardSha256",
        ]
    )
    for record in records:
        card = record["card"]
        refs = [
            {
                **ref,
                "registerStatus": register[ref["id"]].get("status", "unrecorded"),
                "pinKind": register[ref["id"]].get("pinKind"),
                "sha256": register[ref["id"]].get("sha256"),
            }
            for ref in card["sources"]
        ]
        reviewers = [{**item, "recordKind": reviewer_kind(item)} for item in card["reviewers"]]
        writer.writerow(
            [
                card["id"],
                card["revision"],
                card["status"],
                card["title"],
                card["math"]["latex"],
                json.dumps(card["math"].get("symbols", [])),
                json.dumps(card["roles"]),
                json.dumps(card.get("parameters", [])),
                json.dumps(card.get("applicability", {})),
                json.dumps(card.get("pipeline", {})),
                json.dumps(reviewers),
                json.dumps(refs),
                card["licenceNote"],
                record["sha256"],
            ]
        )
        source_html: list[str] = []
        for ref in refs:
            source = register[ref["id"]]
            url = source.get("url", "")
            label = esc(ref["id"])
            if urlsplit(url).scheme in {"http", "https"}:
                label = f'<a href="{esc(url)}">{label}</a>'
            source_html.append(
                f"<li>{label}: {esc(ref['locator'])}<br>Basis: {esc(ref['basis'])}; register status: {esc(ref['registerStatus'])}<br><small>Pin kind: {esc(ref['pinKind'])}; SHA256: {esc(ref['sha256'])}</small></li>"
            )
        review_html = (
            "".join(
                f"<li><strong>{esc(item['name'])}</strong> · {esc(item['date'])}<br>{esc(item['recordKind'])}<p>{esc(item['scope'])}</p></li>"
                for item in reviewers
            )
            or "<li>No named reviewer recorded; review remains pending.</li>"
        )
        roles = json.dumps(card["roles"], indent=2)
        parameters = json.dumps(card.get("parameters", []), indent=2)
        context = json.dumps(
            {
                "symbols": card["math"].get("symbols", []),
                "applicability": card.get("applicability", {}),
                "pipeline": card.get("pipeline", {}),
            },
            indent=2,
        )
        rows.append(
            f'<tr><th scope="row">{esc(card["id"])}<br>revision {card["revision"]} · {esc(card["status"])}<p>{esc(card["title"])}</p><p>{esc(card["whyItMatters"])}</p><small>{esc(record["path"])}<br>SHA256 {esc(record["sha256"])}</small></th><td><pre>{esc(card["math"]["latex"])}</pre><pre>{esc(roles)}</pre><details><summary>Symbols, applicability and temporal contract</summary><pre>{esc(context)}</pre></details></td><td><pre>{esc(parameters)}</pre></td><td><ul>{review_html}</ul><ul>{"".join(source_html)}</ul><p>{esc(card["licenceNote"])}</p></td></tr>'
        )
    markup = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Rule review table</title><style>{style}</style></head><body>
<h1>Rule review table</h1><p>{len(records)} cards. Source register SHA256 {register_sha}.</p>
<p>This table preserves recorded reviewer names and scopes. An agent record is not human signoff. Register retrieval status and scoped card review are separate; this tool neither establishes original prose nor promotes any status.</p>
<p>Follow <a href="../rule-review.md">the rule-review checklist</a>. Recompute the worked example independently and inspect source, defaults, units and original explanations.</p>
<div class="table-scroll" tabindex="0" role="region" aria-label="Rule review table"><table><caption>Recorded card, equation, input, default, source and reviewer evidence</caption><thead><tr><th scope="col">Identity and purpose</th><th scope="col">Equation and inputs</th><th scope="col">Parameter units, bounds and default sources</th><th scope="col">Reviewers and source status</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div></body></html>
"""
    status = source_status(records, register, register_sha)
    return {
        "rule-review.html": markup,
        "rule-review.csv": output.getvalue(),
        "source-status.json": encode_status(status),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--require-named-reviewer", metavar="RULE_GLOB")
    args = parser.parse_args()
    try:
        records, register, register_sha = load(args.root, args.require_named_reviewer)
        style = (ROOT / "docs/review/review-table.scss").read_text()
        artifacts = render(records, register, register_sha, style)
        directory = args.output_dir or args.root / "docs/review"
        if args.check:
            stale = [
                name
                for name, value in artifacts.items()
                if not (directory / name).exists() or (directory / name).read_text() != value
            ]
            if stale:
                raise ValueError("Stale rule review artifact: " + ", ".join(stale))
        else:
            directory.mkdir(parents=True, exist_ok=True)
            for name, value in artifacts.items():
                (directory / name).write_text(value)
    except (ValueError, OSError, KeyError, TypeError, yaml.YAMLError) as error:
        raise SystemExit(str(error)) from error
    print(f"Rule review: {len(records)} cards; source/reviewer metadata valid; no status changed")


if __name__ == "__main__":
    main()
