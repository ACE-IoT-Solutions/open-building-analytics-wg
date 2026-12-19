"""Read-only schedule/runtime card, literal authority and custody validation; no evaluator."""

import hashlib
import json
from pathlib import Path

from scripts.r12_schema_admission import R12_PATHS
from scripts.source_sql_custody import PATHS as SQL_PATHS

from scripts.schedule_runtime_source_locations import source_path

PROFILE = "openfdd-schedule-runtime-pg17.12-source-v1"
EVIDENCE = "docs/evidence/openfdd-schedule-runtime-metadata-20261215"
KINDS = {"healthy", "fault", "boundary", "missing", "gap", "gate_off", "irregular"}
INVENTORIES = {
    "source-custody.json": "52ba852f2f5f943edfbeaee8ed1c6b694409590addf5e5eaef8e60a6d6df481b",
    "protected-preimages.json": "cfaf4e2d12d78e45ecfc7e975fc133fdc79fe716085806f6190f148c0d7adb21",
}
BYTECODE = (
    "docs/evidence/openfdd-schedule-runtime-source-contract-20261215/"
    "pg17-qualification/__pycache__/observe.cpython-313.pyc"
)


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
    native = {
        "python": "packages/python/src/open_building_analytics/schedule_runtime/public.py",
        "rust": "packages/rust/crates/oba-rules/src/schedule_runtime/mod.rs",
    }
    if card["id"] in R12_PATHS:
        native["r"] = R12_PATHS[card["id"]]
    if card["id"] in SQL_PATHS:
        native["sql"] = SQL_PATHS[card["id"]]
    for language, impl in card["implementations"].items():
        unavailable = impl["status"] == "not_implemented" and impl["path"] is None
        implemented = (
            language in native
            and impl["status"] == "implemented"
            and impl["path"] == native[language]
        )
        if not (unavailable or implemented):
            errors.append(f"Unsupported capability or implementation path: {language}")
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
    """Preserve source authority and prior rule content through this native admission.

    The whole-checkout snapshot records the earlier metadata-only phase. Its code,
    reports and generated assets are historical evidence, not a future code freeze.
    """
    evidence = root / EVIDENCE / "_generated"
    errors = []
    for name, expected in INVENTORIES.items():
        if digest(evidence / name) != expected:
            errors.append(f"Historical custody inventory changed: {name}")
    if errors:
        return errors
    for path, expected in json.loads((evidence / "source-custody.json").read_text()).items():
        # This single snapshot entry is generated interpreter bytecode, not source.
        if path == BYTECODE:
            continue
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
    from scripts.unitary_profile_custody import before_profiles, preserves_global_card

    from scripts.firstsix_sql_custody import before_sql
    from scripts.firstsix_sql_custody import preserves_card as preserves_firstsix_sql_card
    from scripts.aircx_r_custody import preserves_card as preserves_aircx_r_card
    from scripts.aircx_sql_custody import preserves_card as preserves_aircx_sql_card
    from scripts.apar_r_custody import preserves_card as preserves_apar_r_card

    from scripts.vpacc_r_custody import preserves_card as preserves_vpacc_r_card
    from scripts.r_screening_admission import preserves_notes as preserves_screening_notes
    from scripts.r12_card_custody import preserves_metadata as preserves_r12_metadata
    from scripts.ocl_metadata_custody import preserves_metadata as preserves_ocl_metadata

    new = before_profiles(before_sql(new))
    new["properties"]["pipeline"]["oneOf"] = new["properties"]["pipeline"]["oneOf"][:-1]
    new["allOf"] = new["allOf"][:-2]
    if new != old:
        errors.append("Existing schema branches changed")
    protected = json.loads((evidence / "protected-preimages.json").read_text())
    for path, expected in protected.items():
        preserved = path.startswith(("rules/", "classifiers/", "licenses/")) or path in {
            "LICENSE",
            "docs/LICENSING.md",
            "docs/THIRD_PARTY_NOTICES.md",
        }
        if (
            preserved
            and (not (root / path).is_file() or digest(root / path) != expected)
            and not preserves_global_card(root, path, expected)
            and not preserves_firstsix_sql_card(root, path, expected)
            and not preserves_apar_r_card(root, path, expected)
            and not preserves_aircx_r_card(root, path, expected)
            and not preserves_aircx_sql_card(root, path, expected)
            and not preserves_vpacc_r_card(root, path, expected)
            and not preserves_screening_notes(root, path, expected)
            and not preserves_r12_metadata(root, path, expected)
            and not preserves_ocl_metadata(root, path, expected)
            and not preserves_generated_index(root, path, expected)
        ):
            errors.append(f"Preexisting protected file changed: {path}")
    return errors


def preserves_generated_index(root: Path, relative: str, original_sha: str) -> bool:
    """Accept frozen generated indexes, including the reviewed123-card catalog."""
    return (
        relative == "rules/index.yaml"
        and original_sha == "326cf123f418067546d69ae80dbff83b4729680db69ec52512b3de1678236b55"
        and (root / relative).is_file()
        and digest(root / relative)
        in {
            "2ee7ba5a476b7842c2769c45bd2c37cd1114780ab7cecf11085c98e00b3a3c0a",
            "e314c16af0afaa1be5cdf44394f2db8be0c4d81a4953e72924e8e4721a5e8276",
            "e66408e91118a02b012b8d2ef7a1e88ba8a62fe51933ff69df27b0db366a5f8b",
            # Exact123-card output; per-row review in utility public admission evidence.
            "d9cece2c31ec1652edbea4904cb1033ba3dda35beeae92b9358db3b442dce780",
            # Maintained127-card output: old123 rows exact; three Zone cards and VAV-2 added.
            "cc3050caf12338a143b5a2e22b8fdd18196fe7bfdae07f71df9f32176bf4627d",
        }
    )
