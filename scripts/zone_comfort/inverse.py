"""Peel only exact reviewed whole zone postimages; unknown changes remain unchanged."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAIRS = {
    "roles": {
        "before": {
            "path": "docs/evidence/zone-comfort-native-20261218/shared-inverse/roles/before.json",
            "sha256": "0c9e5aefe3cad878087a08b7d325fee79379d4f01cdd1803a75233bc33a26f56",
            "canonical": "aae19c98d3576730d01f7343819fd1f53efc1fb8b596e1efd18d540bd8d64d61",
        },
        "after": {
            "path": "docs/evidence/zone-comfort-native-20261218/shared-inverse/roles/after.json",
            "sha256": "4032a1646de94791dc5fe5576f53cbe3874d302d2e8ef79875f820686a688769",
            "canonical": "3ffe5881fe526e8882ca16162dbd9b62b16df11cff094aa0f07d66574f5ffc8c",
        },
    },
    "schema": {
        "before": {
            "path": "docs/evidence/zone-comfort-native-20261218/shared-inverse/schema/before.json",
            "sha256": "b77be9a0388de9e59f72de80f95ad9e4ca2b58225cd580dc2f0f34b1cc562b21",
            "canonical": "0ac793199134aac9bec75ac00b28633ececc80f8f6ea280beffbc96680549768",
        },
        "after": {
            "path": "docs/evidence/zone-comfort-native-20261218/shared-inverse/schema/after.json",
            "sha256": "2be77a9b593243eb8125e8904fc4d0a0d40a3a95129563a6d51cf45115f0938e",
            "canonical": "23d08ed7af4d025dc8e96f383b927753bd8905fd4f48cdaf4080e928cc24e018",
        },
    },
}


def canonical(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()


def before(value, kind):
    pair = PAIRS[kind]
    if canonical(value) != pair["after"]["canonical"]:
        return value
    snapshots = {}
    for state, reference in pair.items():
        path = ROOT / reference["path"]
        current = ROOT
        relative = Path(reference["path"])
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Invalid zone inverse path")
        for part in relative.parts:
            current = current / part
            if current.is_symlink():
                raise ValueError("Aliased owned zone inverse witness component")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != reference["sha256"]:
            raise ValueError("Zone whole inverse witness drift")
        snapshots[state] = json.loads(raw)
        if canonical(snapshots[state]) != reference["canonical"]:
            raise ValueError("Zone inverse canonical identity drift")
    if canonical(value) != canonical(snapshots["after"]):
        raise ValueError("Unknown zone postimage")
    return snapshots["before"]


def before_zone_roles(value):
    from scripts.terminal_setback.roles_custody import before_terminal_setback_roles

    return before(before_terminal_setback_roles(value), "roles")


def before_zone_schema(value):
    from scripts.terminal_setback.schema_custody import before_terminal_setback_schema

    return before(before_terminal_setback_schema(value), "schema")
