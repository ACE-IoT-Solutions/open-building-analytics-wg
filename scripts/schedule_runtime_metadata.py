"""Read-only schedule/runtime card, literal authority and custody validation; no evaluator."""

import hashlib
import json
from pathlib import Path

from scripts.schedule_runtime_source_locations import source_path

PROFILE = "openfdd-schedule-runtime-pg17.12-source-v1"
EVIDENCE = "docs/evidence/openfdd-schedule-runtime-metadata-20261215"
KINDS = {"healthy", "fault", "boundary", "missing", "gap", "gate_off", "irregular"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_schedule_runtime(path: Path, root: Path) -> list[str]:
    card = json.loads(path.read_text())
    source = card["pipeline"]["scheduleRuntime"]["sourceId"]
    slug = source.lower()
    base = root / "spec/profiles" / PROFILE
    errors = []
    definition = json.loads((base / f"{slug}.json").read_text())
    for key, value in definition.items():
        if card.get(key) != value:
            errors.append(f"{key} differs from reviewed static source definition")
    sources = {s["id"] for s in json.loads((root / "spec/sources.json").read_text())["sources"]}
    if any(s["id"] not in sources for s in card["sources"]):
        errors.append("Unknown source identity")
    roles = {
        r["name"]: r for r in json.loads((root / "spec/roles/oba-roles.json").read_text())["roles"]
    }
    for role in card["roles"]["required"] + card["roles"]["optional"]:
        if any(roles.get(role["name"], {}).get(k) != role[k] for k in ("unit", "quantityKind")):
            errors.append(f"Qualified role mismatch: {role['name']}")
    for language, impl in card["implementations"].items():
        if impl["status"] != "not_implemented" or impl["path"] is not None:
            errors.append(f"Premature capability: {language}")
    corpus = json.loads((base / "_generated" / f"{slug}-corpus.json").read_text())["members"]
    kinds = set()
    for member in corpus:
        folder = path.parent / "vectors" / member["id"]
        kinds.update(set(member["coverage"]) & KINDS)
        for name, expected in member["files"].items():
            if not (folder / name).is_file() or digest(folder / name) != expected:
                errors.append(f"Literal bytes changed: {member['id']}/{name}")
        authority = json.loads((folder / "authority.json").read_text())
        for local, original in [
            ("request.json", "sourceRequest"),
            ("expected.json", "sourceExpected"),
        ]:
            if (folder / local).read_bytes() != (root / authority[original]).read_bytes():
                errors.append(f"Literal source differs: {member['id']}/{local}")
    if kinds != KINDS:
        errors.append(f"Missing minimum source-domain kinds: {sorted(KINDS - kinds)}")
    if {p.name for p in (path.parent / "vectors").iterdir()} != {m["id"] for m in corpus}:
        errors.append("Vector set differs from frozen corpus")
    if {f["kind"] for f in card["figures"]} != {"equipment", "logic", "timing"}:
        errors.append("Missing teaching figure type")
    for figure in card["figures"]:
        if not (path.parent / figure["path"]).is_file():
            errors.append(f"Missing figure {figure['path']}")
    notes = (path.parent / "notes.md").read_text()
    for number in range(1, 15):
        if f"## {number}. " not in notes:
            errors.append(f"Missing definition-of-done item {number}")
    return errors


def validate_custody(root: Path) -> list[str]:
    evidence = root / EVIDENCE / "_generated"
    errors = []
    for path, expected in json.loads((evidence / "source-custody.json").read_text()).items():
        if not source_path(root, path).is_file() or digest(source_path(root, path)) != expected:
            errors.append(f"Source/hand custody changed: {path}")
    for name, key in [("oba-roles.json", "roles"), ("sources.json", "sources")]:
        before = json.loads((evidence / ("preimage-" + name)).read_text())
        after = json.loads(
            (root / ("spec/roles/" if key == "roles" else "spec/") / name).read_text()
        )
        if after[key][: len(before[key])] != before[key]:
            errors.append(f"Old normative rows changed: {name}")
    old = json.loads((evidence / "preimage-rule-card.schema.json").read_text())
    new = json.loads((root / "spec/rule-card.schema.json").read_text())
    new["properties"]["pipeline"]["oneOf"] = new["properties"]["pipeline"]["oneOf"][:-1]
    new["allOf"] = new["allOf"][:-2]
    if new != old:
        errors.append("Existing schema branches changed")
    protected = json.loads((evidence / "protected-preimages.json").read_text())
    allowed = {
        "spec/rule-card.schema.json",
        "spec/roles/oba-roles.json",
        "spec/sources.json",
        "scripts/validate_cards.py",
    }
    for path, expected in protected.items():
        if path not in allowed and (not (root / path).is_file() or digest(root / path) != expected):
            errors.append(f"Preexisting protected file changed: {path}")
    return errors
