"""Exact private physical card fixtures; metadata only, never change production cards."""

import hashlib
import json
from pathlib import Path

from packages.axon.harness.apar_api import IDS, PATH, same
from packages.axon.harness.apar_metadata import authority

PIN = "docs/evidence/apar-axon-private-source-20261216/_generated/cards28.json"


def proposed(repository: Path, variant: str) -> list[dict]:
    if variant not in {"private-positive", "private-bad-card"}:
        raise ValueError("Unknown exact physical fixture")
    pins = json.loads((repository / PIN).read_text())
    frozen = authority()["cards"]
    rows = []
    for identity in IDS:
        pin = next(row["card"] for row in pins if row["ruleId"] == identity)
        before = (repository / pin["path"]).read_bytes()
        if hashlib.sha256(before).hexdigest() != pin["sha256"]:
            raise ValueError("Original physical card is not exact: " + identity)
        card = json.loads(before)
        if not same(card, frozen[identity]):
            raise ValueError("Frozen full card differs")
        card["implementations"]["axon"]["status"] = "implemented"
        card["implementations"]["axon"]["path"] = PATH
        permitted = ["/implementations/axon/status", "/implementations/axon/path"]
        if variant == "private-bad-card":
            card["id"] = "invalid-" + identity
            permitted.append("/id")
        after = (json.dumps(card, indent=2, ensure_ascii=False) + "\n").encode()
        rows.append(
            {
                "ruleId": identity,
                "path": pin["path"],
                "before": before,
                "after": after,
                "permittedPointers": permitted,
            }
        )
    return rows


def manifest(repository: Path) -> dict:
    variants = []
    for variant in ("private-positive", "private-bad-card"):
        rows = []
        for row in proposed(repository, variant):
            rows.append(
                {key: row[key] for key in ("ruleId", "path", "permittedPointers")}
                | {
                    "beforeSha256": hashlib.sha256(row["before"]).hexdigest(),
                    "afterSha256": hashlib.sha256(row["after"]).hexdigest(),
                    "beforeBytes": len(row["before"]),
                    "afterBytes": len(row["after"]),
                }
            )
        variants.append({"variant": variant, "cards": rows})
    return {
        "format": "oba-apar-axon-private-physical-proposal-v1",
        "scope": "Ordinary copies only;28 real cards stay NIM. Positive permits only reviewed status/path; bad-card additionally changes exact card ID to prove full closure before payload. No scientific inputs/expected/kernel/source-reference edits.",
        "variants": variants,
    }


def apply(repository: Path, stage: Path, output: Path, variant: str) -> None:
    """Apply only frozen postimages in an owned ordinary copy, after source review."""
    repository, stage = repository.resolve(), stage.resolve()
    if (
        stage == repository
        or not stage.is_relative_to(Path("/tmp").resolve())
        or (stage / ".git").exists()
    ):
        raise ValueError("Private physical fixture requires an ordinary external /tmp source copy")
    output.mkdir()
    rows = proposed(repository, variant)
    for row in rows:
        path = stage / row["path"]
        if path.read_bytes() != row["before"]:
            raise ValueError("Stage preimage differs: " + row["path"])
    for row in rows:
        name = row["ruleId"]
        (output / (name + "-before.json")).write_bytes(row["before"])
        (output / (name + "-after.json")).write_bytes(row["after"])
        (stage / row["path"]).write_bytes(row["after"])
    (output / "manifest.json").write_text(json.dumps(manifest(repository), indent=2) + "\n")
