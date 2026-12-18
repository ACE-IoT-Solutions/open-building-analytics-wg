"""Exact reviewed RESET/TRIM overlay before projecting historical metadata tests.

Baseline hashes were derived from full commit 8cbfc59b922e57c4aade4299eb2ed449818dfb72.
Tests never consult Git history. Generated intake drafts remain historical artifacts.
"""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil

from scripts.reset_trim_metadata import validate_custody, validate_reset_trim
from conformance.tests.schedule_runtime_admission_support import before_schedule, preceding_cards

PROFILE = "openfdd-reset-trim-pg17.12-fixed-v1"
IDS = {"openfdd.reset-1", "openfdd.trim-1"}
EVIDENCE = Path("docs/evidence/openfdd-reset-trim-authority-20261215")
PREIMAGES = Path("docs/evidence/reset-trim-native-admission/_generated/pre-admission")
PATHS = {
    "python": "packages/python/src/open_building_analytics/reset_trim/public.py",
    "rust": "packages/rust/crates/oba-rules/src/reset_trim/mod.rs",
}
NOTES = (
    "Explicit fixed-profile retrospective JSON batch; full timeline and exact nullable source "
    "summary. Generic batch and streaming routes refuse this family."
)
PROFILE_PINS = {
    "reset-1.json": "9eb02bffea59c1bc8c45b24ea9771f0343763f59eb98d561213bbb3140207b73",
    "trim-1.json": "43a7ff46698e2ac446ce426f000035830f6d7136a08bea44c9bd5286f09be83e",
    "reset-1-corpus.json": "73baf47a07c0a3989e692d09198758718357213238d5283d7e92f89fbeecfaf1",
    "trim-1-corpus.json": "86c98be57759b1c8802d331da8403c3980fa8f5d939d3b121e98256b75af8ad5",
}
CARD_PREIMAGE_PINS = {
    "reset-1": "5c7ef77fdb0aab17a01945fd95ebb905a5384f6cf5b1e52af68e1c47757f1d09",
    "trim-1": "2ce09ffcf029a223ba4543591d1f15da8fefe1874821423de6f5539828e3c218",
}
DRAFT_PINS = {
    "reset-1": "fc6f4ce2cd02331100d5d7ee43595161d2e5baac4a2f84ebdd1af0619a32101f",
    "trim-1": "ef9bfeda37cf70501dfee51344c5d605c183dfaaeb2e816193b0e4ec0bf0e0b4",
}


def read(path):
    return json.loads(path.read_bytes())


def canonical_sha(document):
    content = json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(content.encode()).hexdigest()


def _project(document, group, identity, name, count, addition_sha, prior_sha):
    result = deepcopy(document)
    rows = result[group]
    assert len(rows) == count and len({row[identity] for row in rows}) == count
    additions = [row for row in rows if row[identity] == name]
    assert len(additions) == 1 and canonical_sha(additions[0]) == addition_sha
    result[group] = [row for row in rows if row[identity] != name]
    assert canonical_sha(result) == prior_sha
    return result


def historical_roles(document):
    return _project(
        before_schedule(document, "roles"),
        "roles",
        "name",
        "discharge_air_static_pressure_reset_request_count",
        79,
        "79488ca143c791f10248bf7a0416271578192bd7d368422c7644302701c27a1b",
        "6d3f4db9fc220b04e55171b15ccd59ee1ebda69b2d7df05648cb7152a4bba8ef",
    )


def historical_sources(document):
    return _project(
        before_schedule(document, "sources"),
        "sources",
        "id",
        "openfdd-reset-trim-e75c9d7",
        24,
        "f2e6cf226d88307e225178ae921ef04761308ced135dbc018c7863e2b7fd5237",
        "6db13afab9c7475d2e358c030fa5129245a54698d2401243064806078c7c42bd",
    )


def historical_schema(document):
    """Prove only the dedicated branch and native path whitelist were appended."""
    pipeline = {
        "type": "object",
        "properties": {
            "resetTrim": {
                "type": "object",
                "properties": {
                    "profileId": {"const": PROFILE},
                    "sourceId": {"enum": ["RESET-1", "TRIM-1"]},
                },
                "required": ["profileId", "sourceId"],
                "additionalProperties": False,
            }
        },
        "required": ["resetTrim"],
        "additionalProperties": False,
    }
    absent = {"properties": {"status": {"const": "not_implemented"}, "path": {"type": "null"}}}
    implementations = {
        language: {
            "oneOf": [
                absent,
                {
                    "properties": {
                        "status": {"const": "implemented"},
                        "path": {"const": PATHS[language]},
                    }
                },
            ]
        }
        if language in PATHS
        else absent
        for language in ("python", "rust", "sql", "r", "axon", "cdl")
    }
    identities = [
        {
            "properties": {
                "id": {"const": "openfdd." + slug},
                "pipeline": {
                    "properties": {"resetTrim": {"properties": {"sourceId": {"const": source}}}}
                },
            }
        }
        for slug, source in (("reset-1", "RESET-1"), ("trim-1", "TRIM-1"))
    ]
    branch = {
        "if": {"properties": {"pipeline": {"required": ["resetTrim"]}}},
        "then": {
            "properties": {
                "family": {"const": "openfdd"},
                "specVersion": {"const": "0.4.0"},
                "status": {"const": "draft"},
                "logic": {"properties": {"kind": {"const": "procedural"}}},
                "implementations": {"properties": implementations},
            },
            "oneOf": identities,
        },
    }
    reverse = {
        "if": {"properties": {"id": {"enum": ["openfdd.reset-1", "openfdd.trim-1"]}}},
        "then": {"properties": {"pipeline": pipeline}},
    }
    from scripts.unitary_profile_custody import before_profiles

    from scripts.firstsix_sql_custody import before_sql

    result = before_schedule(before_profiles(before_sql(document)), "schema")
    assert result["properties"]["pipeline"]["oneOf"].pop() == pipeline
    assert result["allOf"][-2:] == [branch, reverse]
    del result["allOf"][-2:]
    assert (
        canonical_sha(result) == "6cebe8ba4939ea1a4690a355cc635a93a2bf09855a684abebc3dd6407ad6391b"
    )
    return result


def preceding_card_bytes(root, path):
    """Peel only independently pinned SQL6, unitary14, R28 and R17 metadata."""
    from scripts.apar_r_custody import historical_bytes as before_r
    from scripts.aircx_r_custody import historical_bytes as before_aircx_r
    from scripts.firstsix_sql_custody import CARD_PINS, PREIMAGES as SQL_PREIMAGES, preserves_card
    from scripts.unitary_profile_custody import PREIMAGES as SZ_PREIMAGES, preserves_global_card
    from scripts.schedule_runtime_metadata import EVIDENCE

    relative = path.relative_to(root).as_posix()
    if relative in {f"rules/openfdd/econ-{number}/card.yaml" for number in range(1, 7)}:
        from scripts.r12_card_custody import historical_bytes as before_r12

        return before_r12(root, relative)
    if relative.startswith("rules/aircx/"):
        return before_aircx_r(root, path)
    if relative in CARD_PINS:
        assert preserves_card(root, relative, CARD_PINS[relative]), relative
        return (root / SQL_PREIMAGES / relative).read_bytes()
    if relative in {f"rules/g36.szvav/fc{n:02}/card.yaml" for n in range(2, 16)}:
        pins = read(root / EVIDENCE / "_generated/protected-preimages.json")
        assert preserves_global_card(root, relative, pins[relative]), relative
        return (root / SZ_PREIMAGES / relative).read_bytes()
    from scripts.vpacc_r_custody import historical_bytes as before_vpacc_r

    return (
        before_vpacc_r(root, path) if relative.startswith("rules/vpacc/") else before_r(root, path)
    )


def prove_admission(root):
    """Prove all old content plus exactly two reviewed new procedural source cards."""
    cards = preceding_cards(root, sorted((root / "rules").glob("*/*/card.yaml")))
    documents = {read(path)["id"]: path for path in cards}
    assert len(cards) == len(documents) == 112 and IDS <= documents.keys()
    digest = hashlib.sha256()
    old = [path for path in cards if read(path)["id"] not in IDS]
    assert len(old) == 110
    for path in old:
        digest.update(
            path.relative_to(root).as_posix().encode()
            + b"\0"
            + preceding_card_bytes(root, path)
            + b"\0"
        )
    assert digest.hexdigest() == "37b290bd51d87cbd672b27bbb0ea46f071ddc727b38ca868aada3239abca672f"
    historical_roles(read(root / "spec/roles/oba-roles.json"))
    historical_sources(read(root / "spec/sources.json"))
    historical_schema(read(root / "spec/rule-card.schema.json"))
    assert not validate_custody(root)
    profile = root / "spec/profiles" / PROFILE
    assert {path.name for path in profile.iterdir()} == PROFILE_PINS.keys()
    for name, sha in PROFILE_PINS.items():
        assert hashlib.sha256((profile / name).read_bytes()).hexdigest() == sha
    for slug, sha in CARD_PREIMAGE_PINS.items():
        before = (root / PREIMAGES / f"{slug}.card.json").read_bytes()
        assert hashlib.sha256(before).hexdigest() == sha
        expected = json.loads(before)
        for language, path in PATHS.items():
            expected["implementations"][language].update(
                path=path, status="implemented", notes=NOTES
            )
        old_prefix = "Reviewed source metadata remains draft with all native targets unavailable. "
        limitations = expected["applicability"]["limitations"]
        assert limitations.startswith(old_prefix)
        expected["applicability"]["limitations"] = (
            "Draft source profile with explicit native Python and Rust retrospective batches. "
            + limitations[len(old_prefix) :]
        )
        path = root / "rules/openfdd" / slug / "card.yaml"
        current = read(path)
        if current != expected:
            from scripts.r12_card_custody import historical_bytes as before_r12

            current = json.loads(before_r12(root, path.relative_to(root).as_posix()))
        assert documents[expected["id"]] == path and current == expected
        assert not validate_reset_trim(path, root)
        # Older generated math/prose (including the former TRIM fallback wording)
        # is historical custody, never an oracle for the reviewed canonical card.
        draft = root / "rules/openfdd/_generated" / f"{slug}.json"
        assert hashlib.sha256(draft.read_bytes()).hexdigest() == DRAFT_PINS[slug]
    for language in PATHS:
        assert (
            sum(
                read(path)["implementations"][language]["status"] in {"implemented", "verified"}
                for path in cards
            )
            == 93
        )


def copy_custody_inputs(source_root, target_root):
    """Copy the validator's exact data dependencies into an isolated mutation corpus."""
    paths = set()
    for name in ("custody.json", "hand-custody.json", "source-identity-erratum-pins.json"):
        relative = EVIDENCE / name
        paths.add(relative)
        for pin in read(source_root / relative)["files"]:
            path = Path(pin["path"])
            assert not path.is_absolute() and ".." not in path.parts
            assert hashlib.sha256((source_root / path).read_bytes()).hexdigest() == pin["sha256"]
            paths.add(path)
    for relative in paths:
        destination = target_root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source_root / relative, destination)
