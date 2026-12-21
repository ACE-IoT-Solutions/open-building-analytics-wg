"""Exact installed VPACC payload/source correspondence before input/DSN access."""

import hashlib
import json
from pathlib import Path
import subprocess
from typing import Any

from packages.sql.harness.apar_artifact import environment
from scripts.vpacc_sql_custody import NAMES, custody_paths

PROBE = r"""
import hashlib,json,sys,importlib.metadata
from pathlib import Path
import vpacc
from vpacc import metadata
metadata.verify()
root=Path(vpacc.__file__).resolve().parent
files={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
       for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
print(json.dumps(dict(root=str(root),provenance=json.loads((root/'source-provenance.json').read_bytes()),
 artifact=json.loads((root/'_artifact.json').read_bytes()),files=files,python=sys.version,
 executable=sys.executable,executableSha256=hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest(),
 runtimeDistributions={n:importlib.metadata.version(n) for n in ('duckdb','psycopg')})))
"""
AUTHORITY = "923b51815bb84fdac71b290e789ca6ad213a9b4e"
PRIMITIVES = "8dd295d5d9f4fd533820be28bebe149ce6a5123c"
PRIMITIVE_WITNESS = "cf7b67e80938a7cc7fde54a1bb944213ca13bf97"
POLICY = "oba-vpacc-6964-corrected-60s-v1"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def source_members(root):
    prefix = root / "packages/sql/vpacc"
    files = sorted(p for p in prefix.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    files.append(root / "packages/sql/vpacc-pyproject.toml")
    return [
        dict(path=p.relative_to(root).as_posix(), bytes=p.stat().st_size, sha256=sha(p))
        for p in files
    ]


def metadata_members(root):
    files = [root / "scripts/vpacc_sql_custody.py", *custody_paths(root)]
    return {p.relative_to(root).as_posix(): sha(p) for p in files}


def inspect(root, python) -> dict[str, Any]:
    if not python:
        raise ValueError("Advertised VPACC requires --vpacc-python/OBA_VPACC_SQL_PYTHON")
    python = Path(python).absolute()
    result = subprocess.run(
        [str(python), "-c", PROBE], env=environment(), capture_output=True, check=False
    )
    if result.returncode:
        raise ValueError(
            "Installed VPACC artifact gate refused: " + result.stderr.decode("utf-8", "replace")
        )
    value = json.loads(result.stdout)
    prov = value["provenance"]
    package = Path(value["root"])
    if package.is_relative_to((root / "packages/sql").resolve()):
        raise ValueError("VPACC requires noneditable installed artifact")
    if sha(root / "packages/sql/vpacc/registry.json") != sha(root / "spec/vpacc/registry.json"):
        raise ValueError("Current VPACC registry differs from native registry")
    if (
        prov.get("production") is not True
        or prov.get("privateFixture") is not False
        or prov.get("phase") != "production"
        or prov.get("policyId") != POLICY
        or prov.get("ids") != sorted("vpacc." + n for n in NAMES)
        or prov.get("authorityCommit") != AUTHORITY
        or prov.get("primitiveWitnessCommit") != PRIMITIVE_WITNESS
        or prov.get("sourceMembers") != source_members(root)
        or prov.get("producerSha256") != sha(root / "packages/sql/tools/prepare_vpacc_artifact.py")
    ):
        raise ValueError("VPACC installed source provenance differs")
    metadata = prov.get("metadataMembers")
    if (
        type(metadata) is not list
        or len(metadata) != 8
        or {r["path"]: r["sha256"] for r in metadata} != metadata_members(root)
    ):
        raise ValueError("VPACC production metadata closure differs")
    primitive = prov.get("primitiveMembers")
    paths = {
        f"packages/sql/unitary_fcu/primitives/{n}"
        for n in (
            "duckdb.sql",
            "postgres-parts.sql",
            "postgres-underflow.sql",
            "postgres-overflow.sql",
            "postgres-operations.sql",
            "README.md",
        )
    }
    if (
        type(primitive) is not list
        or len(primitive) != 6
        or {r["path"] for r in primitive} != paths
    ):
        raise ValueError("VPACC primitive membership differs")
    for r in primitive:
        if (
            r["sourceCommit"] != PRIMITIVES
            or sha(root / r["path"]) != r["sha256"]
            or (root / r["path"]).stat().st_size != r["bytes"]
        ):
            raise ValueError("VPACC qualified primitive source differs")
    from scripts.vpacc_sql_custody import PLAN, inventory

    cards = inventory(root)
    pre = prov.get("cardPreimages")
    if (
        type(pre) is not list
        or len(pre) != 3
        or {r["path"]: r["sha256"] for r in pre} != {p: r["before"] for p, r in cards.items()}
    ):
        raise ValueError("VPACC card authority preimages differ")
    actual = value["files"]
    expected = {}
    for r in prov["sourceMembers"]:
        if r["path"].startswith("packages/sql/vpacc/"):
            expected[r["path"].removeprefix("packages/sql/vpacc/")] = r["sha256"]
    for r in primitive:
        expected["_primitives/" + Path(r["path"]).name] = r["sha256"]
    for name in NAMES:
        p = f"rules/vpacc/{name}/card.yaml"
        if sha(root / p) != cards[p]["proposed"]:
            raise ValueError("VPACC canonical card not exact admitted postimage")
        expected["cards/" + name + ".json"] = sha(root / p)
        if sha(root / PLAN / "card-before" / p) != cards[p]["before"]:
            raise ValueError("VPACC original card differs")
    if set(actual) != set(expected) | {
        "source-provenance.json",
        "_artifact.json",
        "artifact_lock.json",
    } or any(actual[p] != h for p, h in expected.items()):
        raise ValueError("VPACC installed payload differs from current source")
    if value["artifact"] != {"sourceCommit": prov["sourceCommit"], "phase": "production"}:
        raise ValueError("VPACC artifact label differs")
    return dict(value, executableRequested=str(python))
