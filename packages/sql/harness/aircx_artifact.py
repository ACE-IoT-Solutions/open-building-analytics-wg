"""Current-source correspondence for an actual noneditable production AIRCx artifact."""

import hashlib
import json
from pathlib import Path
import subprocess
import tomllib
from typing import Any

from packaging.requirements import Requirement
from packaging.version import Version

from packages.sql.harness.apar_artifact import environment
from scripts.aircx_sql_custody import IDS, PLAN, custody_paths, inventory

PROBE = r"""
import hashlib,json,sys,importlib.metadata
from pathlib import Path
import aircx
from aircx import metadata
metadata.verify()
r=Path(aircx.__file__).resolve().parent
dist=importlib.metadata.distribution('oba-native-aircx-sql')
direct=json.loads(dist.read_text('direct_url.json') or '{}')
files={p.relative_to(r).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
 for p in r.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
print(json.dumps(dict(root=str(r),files=files,distributionVersion=dist.version,
 distributionPackage=str(Path(dist.locate_file('aircx')).resolve()),
 editable=direct.get('dir_info',{}).get('editable',False),
 provenance=json.loads((r/'source-provenance.json').read_bytes()),
 artifact=json.loads((r/'_artifact.json').read_bytes()),python=sys.version,
 pythonVersion=list(sys.version_info[:3]),executable=sys.executable,
 executableSha256=hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest(),
 runtimeDistributions={n:importlib.metadata.version(n) for n in ('duckdb','psycopg','psycopg-binary')})))
"""
PREFIX = "packages/sql/aircx/"
AUTHORITY = "cf7b67e80938a7cc7fde54a1bb944213ca13bf97"
POLICY = "oba-aircx-pnnl27338-corrected-v1"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_members(root):
    paths = sorted(
        p for p in (root / PREFIX).rglob("*") if p.is_file() and "__pycache__" not in p.parts
    )
    paths.append(root / "packages/sql/aircx-pyproject.toml")
    return [
        dict(path=p.relative_to(root).as_posix(), bytes=p.stat().st_size, sha256=sha(p))
        for p in paths
    ]


def metadata_members(root):
    paths = [
        root / "scripts/aircx_sql_custody.py",
        root / PLAN / "source-control-pins.json",
        *custody_paths(root),
    ]
    return {p.relative_to(root).as_posix(): sha(p) for p in paths}


def inspect(root, python) -> dict[str, Any]:
    if not python:
        raise ValueError("Advertised AIRCx requires --aircx-python/OBA_AIRCX_SQL_PYTHON")
    executable = str(Path(python).absolute())
    result = subprocess.run(
        [executable, "-c", PROBE], env=environment(), capture_output=True, check=False
    )
    if result.returncode:
        raise ValueError(
            "Installed AIRCx artifact gate refused: " + result.stderr.decode("utf-8", "replace")
        )
    value = json.loads(result.stdout)
    if Path(value["root"]).is_relative_to((root / "packages/sql").resolve()):
        raise ValueError("AIRCx requires a noneditable installed artifact")
    project = tomllib.loads((root / "packages/sql/aircx-pyproject.toml").read_text())["project"]
    if (
        value["editable"] is not False
        or value["distributionPackage"] != value["root"]
        or value["distributionVersion"] != project["version"]
    ):
        raise ValueError("AIRCx requires the declared noneditable installed distribution")
    validate_dependencies(root, value)
    prov = value["provenance"]
    if (
        prov.get("production") is not True
        or prov.get("privateFixture") is not False
        or prov.get("phase") != "production"
        or prov.get("policyId") != POLICY
        or prov.get("authorityCommit") != AUTHORITY
        or prov.get("ids") != sorted(IDS)
        or prov.get("sourceMembers") != source_members(root)
        or prov.get("metadataMembers") != metadata_members(root)
        or prov.get("producerSha256") != sha(root / "packages/sql/tools/prepare_aircx_artifact.py")
    ):
        raise ValueError("AIRCx production source/metadata provenance differs")
    expected = {
        r["path"].removeprefix(PREFIX): r["sha256"]
        for r in prov["sourceMembers"]
        if r["path"].startswith(PREFIX)
    }
    authority = prov["authorityMembers"]
    if authority != authority_members(root):
        raise ValueError("AIRCx authority membership differs")
    for row in authority:
        path = row["path"]
        body = (root / path).read_bytes()
        if len(body) != row["bytes"] or hashlib.sha256(body).hexdigest() != row["sha256"]:
            raise ValueError("Current AIRCx authority differs from qualified input")
        if path.startswith("spec/"):
            destination = "_data/" + path
        elif path.startswith("packages/r/"):
            destination = "_data/calendar/" + path.removeprefix("packages/r/inst/aircx/")
        else:
            destination = "_primitives/" + Path(path).name
        expected[destination] = row["sha256"]
    for path, row in inventory(root).items():
        if sha(root / path) != row["proposed"]:
            raise ValueError("AIRCx canonical capability is not the exact admitted postimage")
        expected["cards/" + row["id"] + ".json"] = row["proposed"]
    files = value["files"]
    if set(files) != set(expected) | {
        "source-provenance.json",
        "_artifact.json",
        "artifact_lock.json",
    } or any(files[path] != digest for path, digest in expected.items()):
        raise ValueError("AIRCx installed payload differs from current source")
    if value["artifact"] != {"sourceCommit": prov["sourceCommit"], "phase": "production"}:
        raise ValueError("AIRCx artifact label differs")
    return dict(value, executableRequested=executable)


def validate_dependencies(root, evidence):
    """Honor declared supported versions; qualification records the actual selected build."""
    project = tomllib.loads((root / "packages/sql/aircx-pyproject.toml").read_text())["project"]
    from packaging.specifiers import SpecifierSet

    if Version(".".join(map(str, evidence["pythonVersion"]))) not in SpecifierSet(
        project["requires-python"]
    ):
        raise ValueError("Installed AIRCx Python version violates its declaration")
    actual = evidence["runtimeDistributions"]
    for text in project["dependencies"]:
        requirement = Requirement(text)
        if Version(actual[requirement.name]) not in requirement.specifier:
            raise ValueError("Installed AIRCx dependency violates its declaration: " + text)
        if requirement.name == "psycopg" and "binary" in requirement.extras:
            if actual["psycopg-binary"] != actual["psycopg"]:
                raise ValueError("Installed psycopg binary distribution version differs")


def authority_members(root):
    """Closed original authority without requiring Git in an ordinary-source archive."""
    body = (root / PLAN / "source-control-pins.json").read_bytes()
    if hashlib.sha256(body).hexdigest() != (
        "0c2357774de11fee2a9e4ff43f4cba8ad55de30018eb03ae44df9880d44f3cf3"
    ):
        raise ValueError("Original AIRCx source/control inventory differs")
    value = json.loads(body)
    rows = value["members"]
    if value["source"] != AUTHORITY or len(rows) != 695 or len({r["path"] for r in rows}) != 695:
        raise ValueError("Original AIRCx source/control membership differs")
    prefixes = ("spec/aircx/", "packages/r/inst/aircx/", "packages/sql/unitary_fcu/primitives/")
    result = [
        row
        for prefix in prefixes
        for row in sorted(rows, key=lambda r: r["path"])
        if row["path"].startswith(prefix)
    ]
    if len(result) != 682:
        raise ValueError("Original AIRCx runtime authority membership differs")
    return result
