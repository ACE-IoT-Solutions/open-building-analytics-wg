"""Expand frozen independent hand data and restore pinned diagnostic/byte witnesses."""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parents[2]
PROOF = ROOT / "docs/evidence/szvav-browser-value-baseline-20261216"
ARCHIVE_SHA = "19e65947ab1912ab3fff1394f995ec36eb0be5cee28024d3d162f1a69a89fe83"
MANIFEST_SHA = "58e2a1993cfa728fc09d38f2f6ddd1042f31fba886da01872a2fc7284cffe08b"


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        while body := stream.read(1024 * 1024):
            value.update(body)
    return value.hexdigest()


def prepare(output: Path) -> dict[str, str]:
    """No candidate evaluator supplies an expected answer or changes original data."""
    manifest_path = PROOF / "_generated/archive-manifest.json"
    archive_path = PROOF / "proof.tar.gz"
    if digest(manifest_path) != MANIFEST_SHA or digest(archive_path) != ARCHIVE_SHA:
        raise ValueError("Frozen SZVAV browser witness archive or inventory differs")
    manifest = {row["path"]: row for row in json.loads(manifest_path.read_bytes())}
    wanted = {
        "campaign/transport-diagnostics-observed.json": output / "diagnostics.json",
        "large36/receipt.json": output / "large-native.json",
    }
    with tarfile.open(archive_path) as archive:
        for name, destination in wanted.items():
            member = archive.getmember(name)
            stream = archive.extractfile(member) if member.isfile() else None
            if stream is None:
                raise ValueError("Missing regular frozen browser witness")
            body = stream.read()
            if hashlib.sha256(body).hexdigest() != manifest[name]["sha256"]:
                raise ValueError("Frozen browser witness body differs")
            destination.write_bytes(body)
    authority = ROOT / "docs/evidence/szvav-large-hand-authority-20261216"
    for ledger in ("freeze.json", "source-pins.json"):
        for record in json.loads((authority / ledger).read_bytes())["files"]:
            if digest(ROOT / record["path"]) != record["sha256"]:
                raise ValueError("Frozen large-hand authority differs")
    spec = importlib.util.spec_from_file_location(
        "frozen_browser_hand_data", authority / "expand.py"
    )
    if spec is None or spec.loader is None:
        raise ValueError("Independent hand-data expander unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    recipes = json.loads((authority / "recipes.json").read_bytes())["recipes"]
    if len(recipes) != 18:
        raise ValueError("Require all 18 original large-hand recipes")
    large = output / "large-hand"
    large.mkdir()
    records = []
    for recipe in recipes:
        for rows in (2000, 100000):
            request, expected = module.expand(recipe, rows, 0)
            folder = large / f"{recipe['id']}-{rows}"
            folder.mkdir()
            for name, value in (("request", request), ("expected", expected)):
                with gzip.open(folder / f"{name}.json.gz", "wt", encoding="utf-8") as stream:
                    json.dump(value, stream, separators=(",", ":"), allow_nan=False)
            records.append({"recipe": recipe["id"], "ruleId": recipe["ruleId"], "rows": rows})
    (large / "receipt.json").write_text(json.dumps({"records": records}, indent=2) + "\n")
    observed = json.loads((output / "large-native.json").read_bytes())["records"]
    if {(r["recipe"], r["rows"]) for r in observed} != {(r["recipe"], r["rows"]) for r in records}:
        raise ValueError("Large native byte witnesses differ from the 36 original recipes")
    with tarfile.open(archive_path) as archive:
        for record in observed:
            name = f"large36/{record['recipe']}-{record['rows']}.json.gz"
            member = archive.getmember(name)
            stream = archive.extractfile(member) if member.isfile() else None
            if stream is None:
                raise ValueError("Missing regular frozen large native body")
            body = stream.read()
            if hashlib.sha256(body).hexdigest() != manifest[name]["sha256"]:
                raise ValueError("Frozen compressed native body differs")
            if hashlib.sha256(gzip.decompress(body)).hexdigest() != record["rawSha256"]:
                raise ValueError("Frozen complete native response differs")
            folder = large / f"{record['recipe']}-{record['rows']}"
            (folder / "rust-cli.json.gz").write_bytes(body)
    return {
        "SZVAV_DIAGNOSTICS": str(output / "diagnostics.json"),
        "SZVAV_LARGE_INPUTS": str(large),
        "SZVAV_LARGE_NATIVE": str(output / "large-native.json"),
        "OA_BROWSER_PROOF": str(output / "oa-browser"),
    }
