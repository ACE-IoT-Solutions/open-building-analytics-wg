"""Peel only the exact reviewed schedule admission from older metadata proofs."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[2]
PREIMAGE = ROOT / "docs/evidence/openfdd-schedule-runtime-metadata-20261215/_generated"
PINS = {
    "roles": (
        "preimage-oba-roles.json",
        "c8aeb0fffcd18e6dd22062e1122627334c025ca556999e70fd71fd4549b4ef11",
        "7a63fe4a550b04eaaff6df2db73c76a193bec0ab6f6becc8fb6025dcf2a5c8f8",
    ),
    "sources": (
        "preimage-sources.json",
        "9d26f0ad13ca7b4f939961b67e6c3255950aace85d4ff9bd8d78810bc6ff9e78",
        "eaa45d07be76585690901769f392246f1667669885692e78e8724c90444fda5f",
    ),
    "schema": (
        "preimage-rule-card.schema.json",
        "3bc4ea0f69b27f9401e368806a88e7572a2348b381d83e480e516b154816c2f8",
        "4e856e60d856796e9b96e40e6ce3af1c99f12a0d70e072391285dcc2466509d7",
    ),
}
CARD_PINS = {
    "sched-1": "cc4dee50416354bbbf3eb8b026bc6b45a64917a4f51e762a01bd192c0a2bd6d9",
    "sched-247": "aaf66d810532df20546a515519b1c2abcff2bd114f6f39e24a4db7d144b42712",
    "sched-motor-offhrs": "eae96bbe2d5858ed09f54ecc5f92bc16e059a908627421d5dafb3e23d99561bc",
    "short-cycle": "c644dd1aafd428ada5fc562796adfbe1fe134d1319f4dd035b96eac1d58f81f1",
}
IDS = {"openfdd." + slug for slug in CARD_PINS}


def canonical_sha(document):
    body = json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(body.encode()).hexdigest()


def before_schedule(document, kind):
    """Reject every unreviewed mutation before projecting a historical proof."""
    if kind == "roles":
        from scripts.chilled_water.custody import before_chilled_water_roles
        from scripts.cw_primary.custody import before_primary_cw_roles

        document = before_chilled_water_roles(before_primary_cw_roles(document))
    filename, prior, admitted = PINS[kind]
    actual = canonical_sha(document)
    if actual == prior:
        return deepcopy(document)
    assert actual == admitted, f"Unreviewed schedule {kind} projection"
    preimage = json.loads((PREIMAGE / filename).read_bytes())
    assert canonical_sha(preimage) == prior
    return preimage


def preceding_cards(root, cards):
    """Peel authenticated later profiles, then the four pinned schedule additions."""
    from scripts.minimum_oa.validate import validate
    from conformance.tests.cw_primary_history_support import preceding_cards as before_cw

    cards = before_cw(root, cards)

    chw = root / "rules/openfdd/chw-1/card.yaml"
    if chw in cards:
        from scripts.chilled_water.validate import validate as validate_chw

        from scripts.chilled_water.admission import unavailable_bytes
        from conformance.chilled_water import capability, membership

        preserved = unavailable_bytes(root)
        old_card = preserved["rules/openfdd/chw-1/card.yaml"]
        digest = hashlib.sha256(chw.read_bytes()).hexdigest()
        assert digest in {
            "ab678d40c82f0a49cea69ab4e05db655516fad646a9d1cf2200d251d99ba8f07",
            "f2b886673a7e5dccfbed77696aaa6b3dd0159aa6532509b70aa225db1bb38ff9",
        }, "Unreviewed CHW card postimage"
        result = validate_chw(root)
        assert result["cases"] == 66
        if chw.read_bytes() == old_card:
            assert result["availability"] == "metadata_only"
            assert all((root / name).read_bytes() == body for name, body in preserved.items())
        else:
            assert result["availability"] == "qualified"
            # Exact registered snapshots before/after the reviewed primary-CW qualification.
            # These pins come from its immutable five-postimage ledger, not current bytes.
            assert hashlib.sha256(
                (root / "spec/evaluation-profiles/registry.json").read_bytes()
            ).hexdigest() in {
                "ad26b2a632efe15cd7fbb28447599693f7b07e1739348dee31187626970b8b61",
                "b8f3649de729d0814a6cdc2cdcd1739798817e13ba3336e9a7b85b36a25dc088",
            }, "Unreviewed registered profile registry snapshot"
            _, reference = membership(root)  # full933/closed66 source and physical qualification
            card = json.loads(chw.read_bytes())
            for language in ("python", "rust"):
                capability(root, card, language, reference)
        cards = [path for path in cards if path != chw]
    oa = root / "rules/openfdd/oa-1/card.yaml"
    if oa in cards:
        assert hashlib.sha256(oa.read_bytes()).hexdigest() in {
            "c5f02312c3d556d4ae851ad4c5d4063572c24f483887996df4852d05f172d35e",
            "9dd056d77773926c3b6e7d15df0db9a22792a35c4cad65282559b754bf993a07",
        }
        result = validate(root)
        assert result["cases"] == 101 and result["availability"] in {"metadata_only", "qualified"}
        cards = [path for path in cards if path != oa]
    additions = [path for path in cards if json.loads(path.read_bytes())["id"] in IDS]
    if not additions:
        return cards
    assert len(additions) == len(CARD_PINS)
    for slug, expected in CARD_PINS.items():
        path = root / f"rules/openfdd/{slug}/card.yaml"
        from scripts.r12_card_custody import preserves_metadata

        assert path in additions and (
            hashlib.sha256(path.read_bytes()).hexdigest() == expected
            or preserves_metadata(root, path.relative_to(root).as_posix(), expected)
        )
    return [path for path in cards if path not in additions]


def copy_custody_inputs(source, target):
    """Give isolated schema mutations the complete source-preservation context."""
    from scripts.schedule_runtime_metadata import BYTECODE, EVIDENCE, INVENTORIES
    from scripts.schedule_runtime_source_locations import OVERLAY, source_path
    from scripts.apar_r_custody import custody_paths
    from conformance.tests.cw_primary_history_support import custody_paths as cw_paths

    evidence = source / EVIDENCE / "_generated"
    for name, expected in INVENTORIES.items():
        assert hashlib.sha256((evidence / name).read_bytes()).hexdigest() == expected
    paths = {
        source_path(source, name)
        for name in json.loads((evidence / "source-custody.json").read_bytes())
        if name != BYTECODE
    }
    for name in json.loads((evidence / "protected-preimages.json").read_bytes()):
        if name.startswith(("rules/", "classifiers/", "licenses/")) or name in {
            "LICENSE",
            "docs/LICENSING.md",
            "docs/THIRD_PARTY_NOTICES.md",
        }:
            paths.add(source / name)
    paths.add(source / OVERLAY)
    from scripts.cw_primary.custody import ROLE_WITNESS

    paths.add(source / ROLE_WITNESS)
    paths.update(cw_paths(source))
    paths.update(custody_paths(source))
    paths.add(source / "scripts/apar_sql_custody.py")
    from scripts.aircx_r_custody import custody_paths as aircx_r_paths

    paths.update(aircx_r_paths(source))
    paths.add(source / "scripts/aircx_r_custody.py")
    from scripts.aircx_sql_custody import custody_paths as aircx_sql_paths

    paths.update(aircx_sql_paths(source))
    paths.add(source / "scripts/aircx_sql_custody.py")
    paths.update(r12_paths(source))
    from scripts.ocl_metadata_custody import custody_paths as ocl_paths

    paths.update(ocl_paths(source))
    paths.add(source / "scripts/r12_card_custody.py")
    from scripts.aircx_sql_schema import EVIDENCE as aircx_sql_schema_evidence

    paths.add(source / "scripts/aircx_sql_schema.py")
    paths.update(
        source / aircx_sql_schema_evidence / name for name in ("before.json.gz", "proposed.json.gz")
    )
    from scripts.vpacc_r_custody import custody_paths as vpacc_r_paths

    paths.update(vpacc_r_paths(source))
    paths.add(source / "scripts/vpacc_sql_custody.py")
    paths.update(
        evidence / name
        for name in (
            *INVENTORIES,
            "preimage-oba-roles.json",
            "preimage-sources.json",
            "preimage-rule-card.schema.json",
        )
    )
    from scripts.unitary_profile_custody import PREIMAGES

    from scripts.firstsix_sql_custody import CARD_PINS, PREIMAGES as SQL_PREIMAGES

    for relative in CARD_PINS:
        preimage = source / SQL_PREIMAGES / relative
        if preimage.is_file():
            paths.add(preimage)
    for condition in range(2, 16):
        relative = f"rules/g36.szvav/fc{condition:02}/card.yaml"
        preimage = source / PREIMAGES / relative
        if preimage.is_file():
            paths.add(preimage)
    if (source / "rules/openfdd/chw-1/card.yaml").is_file():
        from scripts.chilled_water.validate import metadata_paths

        paths.update(metadata_paths(source))
        from conformance.chilled_water import authority_paths
        from scripts.chilled_water.admission import PREIMAGES, unavailable_bytes

        paths.update(authority_paths(source))
        # Validate and copy all three exact registered historical metadata witnesses.
        for name in unavailable_bytes(source):
            preserved = source / PREIMAGES / name
            if preserved.is_file():
                paths.add(preserved)
    for path in paths:
        destination = target / path.relative_to(source)
        if destination.is_file() and destination.read_bytes() == path.read_bytes():
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)


def r12_paths(root):
    """Copy the complete existing authenticated R12 metadata closure into isolated roots."""
    from scripts.r12_card_custody import EVIDENCE, PROPOSAL_SHA, safe_file

    index = EVIDENCE / "proposal.json"
    body = safe_file(root, index)
    if hashlib.sha256(body).hexdigest() != PROPOSAL_SHA:
        raise ValueError("R12 fixture index differs")
    rows = json.loads(body)["records"]
    if len(rows) != 22 or len({r["path"] for r in rows}) != 22:
        raise ValueError("R12 fixture membership differs")
    from scripts.source_sql_custody import custody_paths as source_sql_paths

    paths = [root / index, *source_sql_paths(root)]
    for row in rows:
        for lane, key in (("before", "beforeSha256"), ("proposed", "proposedSha256")):
            relative = EVIDENCE / lane / row["path"]
            if hashlib.sha256(safe_file(root, relative)).hexdigest() != row[key]:
                raise ValueError("R12 fixture witness differs")
            paths.append(root / relative)
    return paths
