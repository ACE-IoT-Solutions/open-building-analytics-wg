"""Owned literal metadata contexts; no evaluator or expected writer."""

import json
from pathlib import Path
import shutil

from scripts.chilled_water import authority_v4 as v4
from scripts.chilled_water.recut import QUALIFIED
from scripts.chilled_water.validate import metadata_paths

ROOT = Path(__file__).resolve().parents[2]


def current_context(destination):
    paths = set(metadata_paths(ROOT))
    _, index = v4.snapshots(ROOT)
    paths.update(ROOT / row["path"] for row in json.loads(index)["files"])
    actual_index = ROOT / v4.v3.NATIVE[0] / "source/_generated/authority-index.json"
    paths.update(ROOT / row["path"] for row in json.loads(actual_index.read_bytes())["files"])
    paths.add(ROOT / v4.TEST_SOURCE)
    from scripts.chilled_water.authority_v6 import PUBLIC_TEST

    paths.add(ROOT / PUBLIC_TEST)
    paths.update((ROOT / v4.EVIDENCE / "v3").glob("*.json"))
    paths.update(path for path in (ROOT / QUALIFIED).rglob("*") if path.is_file())
    for directory in v4.v3.NATIVE:
        paths.update((ROOT / directory / "source/_generated").glob("*.json"))
    for path in paths:
        target = destination / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    return destination


def restore_v4_context(destination):
    """Explicit old metadata fixture, never assume current physical root is v4."""
    from scripts.chilled_water.authority_v6 import HISTORY, METADATA

    body, index = v4.snapshots(ROOT)
    old = {row["path"]: row["sha256"] for row in json.loads(index)["files"]}
    for name in METADATA:
        raw = (ROOT / HISTORY / name).read_bytes()
        assert v4.v3.sha(raw) == old[name]
        (destination / name).write_bytes(raw)
    for directory in v4.v3.NATIVE:
        target = destination / directory / "source/_generated"
        (target / "contract.json").write_bytes(body)
        (target / "authority-index.json").write_bytes(index)
    return destination


def restore_v3_context(destination):
    restore_v4_context(destination)
    source = destination / v4.TEST_SOURCE
    source.parent.mkdir(parents=True, exist_ok=True)
    old = (ROOT / v4.TEST_WITNESS).read_bytes()
    assert v4.v3.sha(old) == v4.OLD_TEST_SHA
    source.write_bytes(old)
    body, index = v4.v3.snapshots(ROOT)
    for directory in v4.v3.NATIVE:
        target = destination / directory / "source/_generated"
        (target / "contract.json").write_bytes(body)
        (target / "authority-index.json").write_bytes(index)
    return destination


ANCHOR_LEDGER = ROOT / v4.EVIDENCE / "anchor-custody.json"
ANCHOR_SHA = "52f727708646beab1f5e1004d953d4aec7959458a05268a768cc845ba42586dc"


def before_chw_v4_build_hook(name, body):
    raw = ANCHOR_LEDGER.read_bytes()
    assert v4.v3.sha(raw) == ANCHOR_SHA
    record = json.loads(raw).get(name)
    if record is None or v4.v3.sha(body) != record["afterSha256"]:
        return body
    before = (ROOT / record["preimagePath"]).read_bytes()
    assert v4.v3.sha(before) == record["beforeSha256"]
    return before
