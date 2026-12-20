"""Independent metadata mutations; no scientific evaluator is imported."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil

import jsonschema
import pytest

from scripts.chilled_water.admission import unavailable_bytes
from scripts.chilled_water.custody import before_chilled_water
from scripts.chilled_water.materialize import EVIDENCE, MANIFEST, PACKET
from scripts.chilled_water.schema_migration import BEFORE, LANGUAGES, PATHS, PROFILE, canonical
from scripts.chilled_water.validate import validate
from scripts.minimum_oa.validate import validator

ROOT = Path(__file__).resolve().parents[2]
CARD = Path("rules/openfdd/chw-1/card.yaml")
METADATA_ERRORS: tuple[type[Exception], ...] = (ValueError, jsonschema.ValidationError, OSError)


def load(name, root=ROOT):
    return json.loads((root / name).read_bytes())


def write(root, name, value):
    (root / name).write_text(json.dumps(value, ensure_ascii=False) + "\n")


@pytest.fixture
def isolated(tmp_path):
    # Full transitive metadata closure in one batch, including original source refs.
    files = {"spec/sources.json", MANIFEST, CARD.as_posix()}
    files.update(
        path.relative_to(ROOT).as_posix() for path in (ROOT / "spec").rglob("*.*") if path.is_file()
    )
    for folder in [
        ROOT / CARD.parent,
        ROOT / PACKET,
        ROOT / "docs/plans/chw1-spec06-migration-20261216",
    ]:
        files.update(
            path.relative_to(ROOT).as_posix() for path in folder.rglob("*") if path.is_file()
        )
    files.add((EVIDENCE / "preservation.json").as_posix())
    files.update(ref["path"] for ref in load(EVIDENCE / "preservation.json")["files"])
    for name in files:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    # Retain the historical metadata-only mutation baseline after live admission.
    for name, body in unavailable_bytes(ROOT).items():
        (tmp_path / name).write_bytes(body)
    return tmp_path


def restamp(root, manifest):
    write(root, MANIFEST, manifest)
    ref = {"path": MANIFEST, "sha256": hashlib.sha256((root / MANIFEST).read_bytes()).hexdigest()}
    registry = load("spec/evaluation-profiles/registry.json", root)
    registry["profiles"][PROFILE] = ref
    write(root, "spec/evaluation-profiles/registry.json", registry)
    card = load(CARD, root)
    for record in card["implementations"].values():
        record["profiles"][PROFILE]["membershipManifest"] = ref
    write(root, CARD, card)


def test_closed_source_metadata_no_evaluation():
    result = validate()
    assert (
        result["cases"] == 66 and result["aggregateCases"] == 64 and result["sourceRefusals"] == 2
    )
    assert result["availability"] == load(MANIFEST)["availability"]
    assert not result["evaluatorsExecuted"]


def test_exact_old_schema_and_unknown_mutation():
    current = load("spec/rule-card.schema.json")
    old = load(EVIDENCE / "preimages/spec/rule-card.schema.json")
    assert before_chilled_water(current) == old and canonical(old) == BEFORE
    changed = deepcopy(current)
    changed["properties"]["family"]["minLength"] += 1
    # The later terminal wrapper rejects an unknown whole schema before inversion.
    with pytest.raises(ValueError):
        before_chilled_water(changed)


@pytest.mark.parametrize("language", LANGUAGES)
def test_complete_card_alternatives(language):
    card = load(CARD)
    cap = card["implementations"][language]["profiles"][PROFILE]
    cap["status"] = "implemented"
    cap["path"] = PATHS.get(language, "some/foreign/implementation")
    schema = validator("rule-card.schema.json", ROOT)
    if language in PATHS:
        schema.validate(card)
        cap["path"] += ".wrong"
    with pytest.raises(jsonschema.ValidationError):
        schema.validate(card)


@pytest.mark.parametrize(
    "mutation", ["identity", "pipeline", "output", "level", "role", "profile-key"]
)
def test_cross_contract_card_rejected(mutation):
    card = load(CARD)
    if mutation == "identity":
        card["id"] = "openfdd.chw-2"
    elif mutation == "pipeline":
        card["pipeline"] = load("rules/openfdd/oa-1/card.yaml")["pipeline"]
    elif mutation == "output":
        card["outputs"] = load("rules/openfdd/oa-1/card.yaml")["outputs"]
    elif mutation == "level":
        card["pipeline"]["chilledWaterLowDelta"]["conformanceLevel"] = 2
    elif mutation == "role":
        card["roles"]["optional"][0]["name"] = "chilled_water_pump_command"
    else:
        profiles = card["implementations"]["python"]["profiles"]
        profiles["unknown-profile"] = profiles.pop(PROFILE)
    with pytest.raises(jsonschema.ValidationError):
        validator("rule-card.schema.json", ROOT).validate(card)


@pytest.mark.parametrize(
    "mutation",
    [
        "duplicate-different",
        "missing",
        "foreign",
        "unqualified",
        "stale",
        "unsafe",
        "expected",
        "attribution",
        "result-kind",
        "basis-kind",
        "extra",
        "preservation",
    ],
)
def test_semantic_integrity_with_rehashed_containers(isolated, mutation):
    root = isolated
    manifest = load(MANIFEST, root)
    first = manifest["cases"][0]
    if mutation == "duplicate-different":
        manifest["cases"][1]["caseId"] = first["caseId"]
    elif mutation == "missing":
        manifest["cases"].pop()
    elif mutation == "foreign":
        first["ruleId"] = "openfdd.chw-2"
    elif mutation == "stale":
        first["request"]["sha256"] = "0" * 64
    elif mutation == "unsafe":
        first["request"]["path"] = "../outside.json"
    elif mutation == "extra":
        (root / CARD.parent / "native-vectors/extra").mkdir()
        write(root, CARD.parent / "native-vectors/extra/expected.json", {})
    elif mutation == "preservation":
        path = EVIDENCE / "preservation.json"
        document = load(path, root)
        document["files"].pop()
        write(root, path, document)
        manifest["sourcePreservation"]["sha256"] = hashlib.sha256(
            (root / path).read_bytes()
        ).hexdigest()
    elif mutation in {"expected", "attribution", "result-kind", "basis-kind"}:
        name = "expected" if mutation == "expected" else "case"
        path = first[name]["path"]
        document = load(path, root)
        if mutation == "expected":
            document["profileId"] = "foreign"
        elif mutation == "attribution":
            document["basis"]["sourceEvidence"] = load(manifest["cases"][1]["case"]["path"], root)[
                "basis"
            ]["sourceEvidence"]
        elif mutation == "result-kind":
            document["resultKind"] = (
                "diagnostic" if document["resultKind"] == "aggregate" else "aggregate"
            )
        else:
            document["basis"]["kind"] = "oba-original-source-diagnostic-projection"
        write(root, path, document)
        first[name]["sha256"] = hashlib.sha256((root / path).read_bytes()).hexdigest()
    restamp(root, manifest)
    if mutation == "unqualified":
        card = load(CARD, root)
        cap = card["implementations"]["python"]["profiles"][PROFILE]
        cap.update(status="implemented", path=PATHS["python"])
        write(root, CARD, card)
    with pytest.raises(METADATA_ERRORS):
        validate(root)


@pytest.mark.parametrize(
    "mutation",
    ["role-map", "numeric-kind", "duplicate-role", "figure-alt", "figure-edge", "recipe"],
)
def test_binding_and_accessible_teaching_integrity(isolated, mutation):
    root = isolated
    if mutation == "recipe":
        path = "docs/plans/chw1-spec06-migration-20261216/roles-registration.json"
        value = load(path, root)
        value["common"]["valueType"] = "boolean"
    elif mutation == "role-map":
        path = "spec/chw-low-delta/v1/role-bindings.json"
        value = load(path, root)
        value["records"][2]["canonicalRole"] = "chilled_water_pump_command"
    elif mutation in {"numeric-kind", "duplicate-role"}:
        path = "spec/roles/oba-roles.json"
        value = load(path, root)
        if mutation == "duplicate-role":
            value["roles"].append(deepcopy(value["roles"][-1]))
        else:
            next(row for row in value["roles"] if row["name"] == "chilled_water_volume_flow_rate")[
                "valueType"
            ] = "boolean"
    else:
        path = "rules/openfdd/chw-1/figures/water-boundary.json"
        value = load(path, root)
        if mutation == "figure-alt":
            value["alt"] = ""
        else:
            value["edges"][0]["to"] = "not-a-node"
    write(root, path, value)
    with pytest.raises(ValueError):
        validate(root)


def test_role_projection_is_exact_and_scientific_mutations_remain_visible():
    from scripts.chilled_water.custody import before_chilled_water_roles

    current = load("spec/roles/oba-roles.json")
    from scripts.cw_primary.custody import before_primary_cw_roles

    current = before_primary_cw_roles(current)
    old = load(EVIDENCE / "preimages/spec/roles/oba-roles.json")
    assert before_chilled_water_roles(current) == old
    changed = deepcopy(current)
    changed["roles"][0]["unit"] = "foreign"
    assert before_chilled_water_roles(changed) == changed
