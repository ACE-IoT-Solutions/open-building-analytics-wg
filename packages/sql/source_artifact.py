"""Non-dispatching installed payload verification; no Git, drivers or caller input."""

import hashlib
import json
from pathlib import Path, PurePosixPath

from .source_layout import IDS, NOTES, PATHS, PHASES, SCHEDULE


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def relative(name):
    if type(name) is not str:
        raise ValueError("Payload path is not text")
    path = PurePosixPath(name)
    if not name or path.is_absolute() or str(path) != name or ".." in path.parts:
        raise ValueError("Unsafe payload path")
    return path


def read(path):
    return json.loads(path.read_bytes())


def closed_files(base, excluded):
    files = {}
    for path in sorted(base.rglob("*")):
        if path.is_symlink():
            raise ValueError("Installed payload contains a symbolic link")
        name = path.relative_to(base).as_posix()
        if path.is_file() and name not in excluded:
            # Runtime caches are never source identity. Consumers run with explicit -B.
            if path.suffix == ".pyc" and "__pycache__" in path.parts:
                continue
            files[name] = digest(path.read_bytes())
    return files


def manifest(base):
    lock = read(base / "artifact_lock.json")
    if type(lock) is not dict or set(lock) != {"manifestSha256"}:
        raise ValueError("Malformed installed artifact lock")
    raw = (base / "_artifact.json").read_bytes()
    if digest(raw) != lock["manifestSha256"]:
        raise ValueError("Installed artifact manifest differs")
    value = json.loads(raw)
    if type(value) is not dict or type(value.get("files")) is not dict:
        raise ValueError("Malformed installed artifact manifest")
    for name in value["files"]:
        relative(name)
    if value["files"] != closed_files(base, {"_artifact.json", "artifact_lock.json"}):
        raise ValueError("Installed artifact closed payload differs")
    return value


def card_lineage(projection, selected, phase):
    row = projection["cards"][selected]
    if type(row) is not dict or set(row) != {"source", "before", "proposed", "path", "images"}:
        raise ValueError("Installed card lineage shape differs")
    canonical = "rules/openfdd/" + selected.removeprefix("openfdd.") + "/card.yaml"
    witness = "docs/plans/source-sql-admission-20261218/_generated/"
    if (
        row["source"] != canonical
        or row["path"] != PATHS[selected]
        or row["before"] != witness + "before/" + canonical
        or row["proposed"] != witness + "after/" + canonical
    ):
        raise ValueError("Installed card lineage path differs")
    images = row["images"]
    if type(images) is not dict or set(images) != set(PHASES):
        raise ValueError("Installed card phase-image membership differs")
    if any(
        type(value) is not str
        or len(value) != 64
        or any(c not in "0123456789abcdef" for c in value)
        for value in images.values()
    ):
        raise ValueError("Installed card phase-image digest is malformed")
    if (
        images["private-positive"] != images["production"]
        or images["default"] == images["production"]
    ):
        raise ValueError("Installed card phase-image consistency differs")
    sources = projection["sourceFiles"]
    if (
        sources.get(row["before"]) != images["default"]
        or sources.get(row["proposed"]) != images["production"]
    ):
        raise ValueError("Installed card independent witness digest differs")
    expected = images["production"] if phase == "production" else images["default"]
    if sources.get(canonical) != expected:
        raise ValueError("Installed canonical card source phase differs")


def verify(base=None, *, expected_projection=None, expected_manifest=None):
    base = Path(__file__).parent if base is None else Path(base)
    value = manifest(base)
    if set(value) != {"files", "phase"}:
        raise ValueError("Malformed root artifact manifest")
    if value.get("phase") not in PHASES:
        raise ValueError("Unknown installed artifact phase")
    if (
        expected_manifest is not None
        and digest((base / "_artifact.json").read_bytes()) != expected_manifest
    ):
        raise ValueError("Artifact differs from current-source inspection")
    provenance = read(base / "source-provenance.json")
    if type(provenance) is not dict:
        raise ValueError("Installed provenance is not an object")
    projection_raw = (base / "source-projection.json").read_bytes()
    if digest(projection_raw) != provenance.get("projectionSha256"):
        raise ValueError("Installed source projection differs")
    if expected_projection is not None and digest(projection_raw) != expected_projection:
        raise ValueError("Artifact source projection is stale")
    projection = json.loads(projection_raw)
    required = {
        "version",
        "sourceCommit",
        "sourceFiles",
        "payload",
        "cards",
        "resources",
        "controls",
        "authority",
    }
    if type(projection) is not dict or set(projection) != required or projection["version"] != 1:
        raise ValueError("Installed projection contract differs")
    if any(
        type(projection[key]) is not dict
        for key in ("sourceFiles", "payload", "cards", "resources", "controls", "authority")
    ):
        raise ValueError("Installed projection maps are malformed")
    if set(projection["cards"]) != set(IDS):
        raise ValueError("Installed projection card identities differ")
    if provenance.get("sourceCommit") != projection["sourceCommit"]:
        raise ValueError("Installed source identity disagrees")
    if (
        provenance.get("sourceFiles") != projection["sourceFiles"]
        or provenance.get("authority") != projection["authority"]
    ):
        raise ValueError("Installed source/authority attribution disagrees")
    destinations = {}
    for lane in ("payload", "resources"):
        for target, origin in projection[lane].items():
            relative(target)
            if target in destinations:
                raise ValueError("Duplicate installed source target")
            destinations[target] = projection["sourceFiles"][origin]
    for target, expected in destinations.items():
        if digest((base / target).read_bytes()) != expected:
            raise ValueError("Installed source bytes differ from reviewed projection")
    generated = {
        "_card_pins.json",
        "source-provenance.json",
        "source-projection.json",
        "schedule_runtime/_artifact.json",
        "schedule_runtime/artifact_lock.json",
    }
    generated.update("cards/" + selected + ".json" for selected in IDS)
    generated.update("schedule_runtime/cards/" + slug + ".json" for slug in SCHEDULE)
    if set(value["files"]) != set(destinations) | generated:
        raise ValueError("Installed projection membership differs")
    if set(provenance) != {
        "sourceCommit",
        "projectionSha256",
        "phase",
        "privateFixture",
        "production",
        "sourceFiles",
        "authority",
    }:
        raise ValueError("Installed provenance membership differs")
    if provenance.get("privateFixture") is not (value["phase"] == "private-positive"):
        raise ValueError("Installed private attribution disagrees")
    if provenance.get("phase") != value["phase"]:
        raise ValueError("Installed artifact phase disagrees")
    if provenance.get("production") is not (value["phase"] == "production"):
        raise ValueError("Installed production attribution disagrees")
    pins = read(base / "_card_pins.json")
    if type(pins) is not dict or set(pins) != set(IDS):
        raise ValueError("Installed twelve-card membership differs")
    for selected in IDS:
        card_lineage(projection, selected, value["phase"])
        raw = (base / "cards" / (selected + ".json")).read_bytes()
        if (
            digest(raw) != pins[selected]
            or pins[selected] != projection["cards"][selected]["images"][value["phase"]]
        ):
            raise ValueError("Installed card bytes differ")
        card = json.loads(raw)
        if type(card) is not dict or card.get("id") != selected or card.get("family") != "openfdd":
            raise ValueError("Installed card identity differs")
        implementations = card.get("implementations")
        sql = implementations.get("sql") if type(implementations) is dict else None
        if type(sql) is not dict:
            raise ValueError("Installed SQL capability is malformed")
        if value["phase"] == "default":
            if sql.get("status") != "not_implemented" or sql.get("path") is not None:
                raise ValueError("Default requires twelve unavailable SQL capabilities")
        elif (
            sql.get("status") != "implemented"
            or sql.get("path") != PATHS[selected]
            or sql.get("expressible") is not True
            or sql.get("reason") is not None
            or sql.get("notes") != NOTES
        ):
            raise ValueError("Installed SQL capability differs")
        slug = selected.removeprefix("openfdd.")
        if slug in SCHEDULE:
            nested = base / "schedule_runtime/cards" / (slug + ".json")
            if nested.read_bytes() != raw:
                raise ValueError("Nested schedule card differs from top-level card")
    if set(manifest(base / "schedule_runtime")) != {"files"}:
        raise ValueError("Malformed nested schedule manifest")
    return value
