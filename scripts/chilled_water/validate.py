"""Closed metadata-only CHW integrity, without importing a scientific implementation."""

import jsonschema
from pathlib import Path

from scripts.minimum_oa.validate import checked, loads, sha, validator
from scripts.chilled_water.materialize import EVIDENCE, MANIFEST, PACKET, case_metadata
from scripts.chilled_water.schema_migration import (
    LANGUAGES,
    OUTPUT,
    PATHS,
    PROFILE,
    RULE,
    pipeline_and_output,
)

ROOT = Path(__file__).resolve().parents[2]
KINDS = {"healthy", "fault", "boundary", "missing", "gate_off", "gap", "irregular"}


def validate(root=ROOT, card_path=None):
    root = Path(root).resolve()
    card_path = root / "rules/openfdd/chw-1/card.yaml" if card_path is None else Path(card_path)
    card = loads(card_path.read_bytes())
    validator("rule-card.schema.json", root).validate(card)
    pipeline, output = pipeline_and_output(root)
    if (
        card["id"],
        card["family"],
        card["status"],
        card["specVersion"],
        card["pipeline"],
        card["outputs"],
    ) != (RULE, "openfdd", "draft", "0.6.0", pipeline, output):
        raise ValueError("CHW identity/pipeline/output/version differs")
    source_ids = {
        item["id"] for item in loads((root / "spec/sources.json").read_bytes())["sources"]
    }
    if any(item["id"] not in source_ids for item in card["sources"]):
        raise ValueError("Unknown source identity")
    registry = loads((root / "spec/evaluation-profiles/registry.json").read_bytes())
    validator("profile-registry.schema.json", root).validate(registry)
    reference = registry["profiles"].get(PROFILE)
    if reference is None or reference["path"] != MANIFEST:
        raise ValueError("Unknown or foreign CHW profile reference")
    manifest = checked(root, reference)
    validator("profile-membership.schema.json", root).validate(manifest)
    expected_header = {
        "schemaVersion": "oba-profile-membership-v2",
        "profileId": PROFILE,
        "transportId": "oba-openfdd-chw-low-dt-json-v1",
        "authorityId": "oba-openfdd-chw-low-dt-hand-source-20261216",
        "outputContractId": OUTPUT,
        "conformanceLevel": 1,
        "family": "openfdd",
    }
    if (
        any(manifest.get(key) != value for key, value in expected_header.items())
        or type(manifest["conformanceLevel"]) is not int
    ):
        raise ValueError("CHW manifest contract identity differs")
    if manifest["availability"] not in ("metadata_only", "qualified"):
        raise ValueError("Unknown availability")
    preservation_path = EVIDENCE / "preservation.json"
    if manifest["sourcePreservation"]["path"] != preservation_path.as_posix():
        raise ValueError("Foreign preservation index")
    if (
        manifest["sourcePreservation"]["sha256"]
        != "e51bc2504a81179748c1a4b6761af5bfcf22731111e4a118a72f08c85f1f7e9d"
    ):
        raise ValueError("Frozen preservation index identity differs")
    preserved = checked(root, manifest["sourcePreservation"])
    for ref in preserved["files"]:
        checked(root, ref, False)
    source_index_path = root / PACKET / "_generated/projected-source-index.json"
    known = loads(source_index_path.read_bytes())["records"]
    if len(known) != 66 or len({item["caseId"] for item in known}) != 66:
        raise ValueError("Closed66authority membership differs")
    members = manifest["cases"]
    pairs = [(member["ruleId"], member["caseId"]) for member in members]
    if pairs != [(RULE, item["caseId"]) for item in known] or len(set(pairs)) != 66:
        raise ValueError("Missing/duplicate/foreign/reordered closed membership")
    kinds, source_errors = set(), 0
    expected_paths = set()
    req_schema = validator("chw-low-delta/v1/request.schema.json", root)
    case_schema = validator("chw-low-delta/v1/case.schema.json", root)
    response_schema = validator("chw-low-delta/v1/response.schema.json", root)
    diagnostic_schema = validator("chw-low-delta/v1/diagnostic.schema.json", root)
    for original, member in zip(known, members, strict=True):
        slug = original["caseId"]
        folder = Path("rules/openfdd/chw-1/native-vectors") / slug
        actual = {}
        for name in ["case", "request", "expected"]:
            path = (folder / (name + ".json")).as_posix()
            if member[name]["path"] != path:
                raise ValueError("Cross-case asset path")
            expected_paths.add(path)
            actual[name] = checked(root, member[name])
        for name in ["request", "expected"]:
            body = (root / folder / (name + ".json")).read_bytes()
            frozen = root / PACKET / "_generated/projected-source-corpus" / slug / (name + ".json")
            if body != frozen.read_bytes() or sha(body) != original[name + "Sha256"]:
                raise ValueError("Literal input/expected differs from independent projection")
        expected = actual["expected"]
        case = actual["case"]
        # Attribution is assembled from the fixed known slug, not caller-supplied refs.
        expected_case = case_metadata(slug, original["kind"], expected, root)
        if case != expected_case or member["kind"] != original["kind"]:
            raise ValueError("Case resultKind/basis/kind/exact hand-source attribution differs")
        case_schema.validate(case)
        req_schema.validate(actual["request"])
        (diagnostic_schema if "error" in expected else response_schema).validate(expected)
        source_errors += "error" in expected
        kinds.add(case["kind"])
    files = {
        path.relative_to(root).as_posix()
        for path in (card_path.parent / "native-vectors").glob("*/*.json")
    }
    if files != expected_paths or kinds != KINDS or source_errors != 2:
        raise ValueError("Extra/missing corpus or seven-kind/two-error obligations differ")
    amended = loads(
        (
            root / "docs/evidence/chw1-public-facade-development-20261216/roles-amended.json"
        ).read_bytes()
    )
    mapping = loads((root / "spec/chw-low-delta/v1/role-bindings.json").read_bytes())
    exact_mapping = {
        "profileId": PROFILE,
        "sourceCommit": "16b34032255f76fc4ff527c094c1b63f6f7085bd",
        "records": amended["roles"],
        "witness": amended["amendment"]["upstreamWitness"],
        "canonicalIdsAreNotSourceJsonKeys": True,
    }
    if mapping != exact_mapping:
        raise ValueError("Source/canonical role mapping differs from reviewed amendment")
    recipe_body = (
        root / "docs/plans/chw1-spec06-migration-20261216/roles-registration.json"
    ).read_bytes()
    if sha(recipe_body) != "22e7fa299c1e78e6e16ede61cfe207563bdfb654cf7688fbf8dbc10b11f0a0f2":
        raise ValueError("Frozen canonical role registration recipe differs")
    recipe = loads(recipe_body)
    role_rows = loads((root / "spec/roles/oba-roles.json").read_bytes())["roles"]
    roles = {row["name"]: row for row in role_rows}
    if len(roles) != len(role_rows):
        raise ValueError("Duplicate canonical role identity")
    for registered in recipe["records"]:
        exact_role = {**recipe["common"], **registered, "grounding": "oba:" + registered["name"]}
        if roles.get(registered["name"]) != exact_role:
            raise ValueError("Canonical numeric role registration differs")
    for row in card["roles"]["required"] + card["roles"]["optional"]:
        if (row["quantityKind"], row["unit"]) != (
            roles[row["name"]]["quantityKind"],
            roles[row["name"]]["unit"],
        ):
            raise ValueError("Role unit/kind differs")
    expected_parameters = {
        "pollSeconds": (300, 1, float.fromhex("0x1.fffffffffffffp+1023")),
        "confirmationSeconds": (900, 0, 3600),
        "minimumDeltaK": (2.222222, 0.555556, 6.666667),
        "requireRunProof": (1, 0, 1),
    }
    if {item["name"] for item in card["parameters"]} != set(expected_parameters) or len(
        card["parameters"]
    ) != 4:
        raise ValueError("Canonical teaching parameter membership differs")
    for item in card["parameters"]:
        if tuple(item[key] for key in ["default", "min", "max"]) != expected_parameters[
            item["name"]
        ] or any(type(item[key]) not in (float, int) for key in ["default", "min", "max"]):
            raise ValueError("Canonical teaching defaults/ranges differ")
    for language in LANGUAGES:
        record = card["implementations"][language]
        if (
            record["status"] != "not_implemented"
            or record["path"] is not None
            or record["expressible"] is not True
            or record["reason"] is not None
            or set(record.get("profiles", {})) != {PROFILE}
        ):
            raise ValueError("Global CHW status/expressibility/profile key differs")
        cap = record["profiles"][PROFILE]
        validator("profile-capability.schema.json", root).validate(cap)
        expected = {
            "schemaVersion": "oba-profile-capability-v2",
            "profileId": PROFILE,
            "outputContractId": OUTPUT,
            "conformanceLevel": 1,
            "status": cap["status"],
            "path": cap["path"],
            "authorityId": expected_header["authorityId"],
            "membershipManifest": reference,
        }
        if cap != expected or type(cap["conformanceLevel"]) is not int:
            raise ValueError("Profile capability binding differs")
        if cap["status"] == "not_implemented" and cap["path"] is None:
            continue
        if (
            language not in PATHS
            or cap["status"] != "implemented"
            or cap["path"] != PATHS[language]
            or manifest["availability"] != "qualified"
        ):
            raise ValueError("Unqualified profile target/path/status")
    notes = (card_path.parent / "notes.md").read_text()
    if any(f"## {number}. " not in notes for number in range(1, 15)):
        raise ValueError("Missing original14DOD notes")
    for figure in card["figures"]:
        checked_figure = loads((card_path.parent / figure["path"]).read_bytes())
        nodes = [node["id"] for node in checked_figure.get("nodes", [])]
        if (
            len(set(nodes)) != len(nodes)
            or not nodes
            or any(
                edge[key] not in nodes
                for edge in checked_figure.get("edges", [])
                for key in ["from", "to"]
            )
        ):
            raise ValueError("Figure graph identifiers or endpoints differ")
        if not checked_figure.get("alt"):
            raise ValueError("Figure needs original accessible description")
    return {
        "profileId": PROFILE,
        "cases": 66,
        "aggregateCases": 64,
        "sourceRefusals": 2,
        "kinds": sorted(kinds),
        "availability": manifest["availability"],
        "evaluatorsExecuted": False,
    }


def validate_card(path, root=ROOT):
    try:
        validate(root, path)
    except (ValueError, KeyError, TypeError, OSError, jsonschema.ValidationError) as error:
        return [str(error)]
    return []


def metadata_paths(root):
    """Complete metadata/source closure for isolated historical-guard fixtures."""
    root = Path(root)
    files = {root / "spec/sources.json", root / MANIFEST, root / EVIDENCE / "preservation.json"}
    for directory in [
        "spec",
        "rules/openfdd/chw-1",
        str(PACKET),
        "docs/plans/chw1-spec06-migration-20261216",
    ]:
        files.update(path for path in (root / directory).rglob("*") if path.is_file())
    files.update(
        root / ref["path"]
        for ref in loads((root / EVIDENCE / "preservation.json").read_bytes())["files"]
    )
    return files
