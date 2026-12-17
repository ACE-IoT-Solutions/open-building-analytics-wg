"""Fail-closed correspondence between Root source and an installed APAR artifact."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
from typing import Any

from scripts.apar_sql_custody import CARDS, custody_paths

PROBE = r"""
import hashlib,json,sys,importlib.metadata
from pathlib import Path
import apar
from apar import metadata
metadata.verify()
root=Path(apar.__file__).resolve().parent
files={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
       for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
print(json.dumps(dict(root=str(root),python=sys.version,executable=sys.executable,
    executableSha256=hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest(),
    runtimeDistributions={n:importlib.metadata.version(n) for n in ('duckdb','psycopg')},
    provenance=json.loads((root/'source-provenance.json').read_bytes()),files=files)))
"""


def environment():
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    env["PYTHONNOUSERSITE"] = "1"
    env["PYTHONOPTIMIZE"] = "0"
    return env


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_files(root):
    """Same closed source/data inputs as the production producer, no output hashes."""
    package = root / "packages/sql/apar"
    paths = {p for p in package.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    paths.update(
        p for p in (root / "packages/sql/unitary_fcu/primitives").rglob("*") if p.is_file()
    )
    paths.update(root / p for p in CARDS)
    paths.update(custody_paths(root))
    paths.update(
        root / p
        for p in (
            "scripts/apar_sql_custody.py",
            "spec/apar/registry.json",
            "spec/apar-binding.schema.json",
            "packages/sql/apar-pyproject.toml",
            "packages/sql/tools/prepare_apar_artifact.py",
        )
    )
    if any(p.is_symlink() for p in paths):
        raise ValueError("APAR production source cannot contain symlinks")
    return {p.relative_to(root).as_posix(): digest(p) for p in paths}


def payload_files(root):
    package = root / "packages/sql/apar"
    values = {
        p.relative_to(package).as_posix(): digest(p)
        for p in package.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }
    for p in (root / "packages/sql/unitary_fcu/primitives").rglob("*"):
        if p.is_file():
            values["_primitives/" + p.name] = digest(p)
    for relative in CARDS:
        values["cards/" + Path(relative).parent.name + ".json"] = digest(root / relative)
    values.update(
        {
            "registry.json": digest(root / "spec/apar/registry.json"),
            "binding.schema.json": digest(root / "spec/apar-binding.schema.json"),
            "original-authority.json": digest(
                root / "docs/evidence/apar-sql-native-20261217/_generated/authority-before.json"
            ),
        }
    )
    return values


def inspect(root, python) -> dict[str, Any]:
    if not python:
        raise ValueError("Advertised APAR SQL requires --apar-python or OBA_APAR_SQL_PYTHON")
    python = Path(python).absolute()
    result = subprocess.run(
        [str(python), "-c", PROBE], env=environment(), capture_output=True, check=False
    )
    if result.returncode:
        raise ValueError(
            "Installed APAR artifact gate refused: " + result.stderr.decode("utf-8", "replace")
        )
    observed = json.loads(result.stdout)
    package = Path(observed["root"])
    if package.is_relative_to((root / "packages/sql").resolve()):
        raise ValueError("Require noneditable installed APAR package, not checkout source")
    provenance = observed["provenance"]
    if (
        provenance.get("production") is not True
        or provenance.get("privatePositive") is not False
        or provenance.get("sourceFiles") != source_files(root)
    ):
        raise ValueError("Installed APAR provenance differs from current production source")
    expected = payload_files(root)
    actual = observed["files"]
    generated = {"source-provenance.json", "_artifact.json", "artifact_lock.json"}
    if set(actual) != set(expected) | generated:
        raise ValueError("Installed APAR payload membership differs from production source")
    if any(actual[p] != h for p, h in expected.items()):
        raise ValueError("Installed APAR payload bytes differ from production source")
    return dict(observed, executableRequested=str(python))
