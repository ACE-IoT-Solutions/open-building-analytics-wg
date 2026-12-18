"""Installed source SQL artifact inspection; preserve child bytes before interpretation."""

import hashlib
import json
import os
from pathlib import Path
import subprocess

PROBE = r"""
import importlib.metadata as metadata
import json
from pathlib import Path
import sys
from packaging.specifiers import SpecifierSet
from oba_source_sql import source_artifact
base = Path(source_artifact.__file__).parent
value = source_artifact.verify()
versions = {name: metadata.version(name) for name in ("duckdb", "psycopg", "psycopg-binary", "packaging")}
if sys.version_info[:2] != (3, 13):
    raise ValueError("Qualification requires declared Python3.13")
if not SpecifierSet("==2.0.1").contains(versions["duckdb"]):
    raise ValueError("DuckDB distribution constraint differs")
if not SpecifierSet(">=3.3,<4").contains(versions["psycopg"]):
    raise ValueError("Psycopg distribution constraint differs")
if versions["psycopg-binary"] != versions["psycopg"]:
    raise ValueError("Psycopg binary version differs")
if not SpecifierSet(">=25").contains(versions["packaging"]):
    raise ValueError("Packaging distribution constraint differs")
dist = metadata.distribution("oba-native-source-sql")
direct = dist.read_text("direct_url.json")
print(json.dumps({
    "module": str(Path(source_artifact.__file__).resolve()), "base": str(base.resolve()),
    "prefix": sys.prefix, "executable": sys.executable, "version": sys.version,
    "flags": {"isolated": sys.flags.isolated, "noUserSite": sys.flags.no_user_site,
              "dontWriteBytecode": sys.dont_write_bytecode},
    "phase": value["phase"], "versions": versions,
    "distributionName": dist.metadata["Name"], "distributionVersion": dist.version,
    "distributionRoot": str(Path(dist.locate_file("oba_source_sql")).resolve()),
    "directUrl": json.loads(direct) if direct else None,
    "projection": (base / "source-projection.json").read_text(),
    "manifest": (base / "_artifact.json").read_text(),
    "lock": (base / "artifact_lock.json").read_text(),
    "driverImports": sorted(name for name in sys.modules if name.split(".")[0] in ("duckdb", "psycopg", "psycopg_binary")),
}, ensure_ascii=True))
"""


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def inspect(python, *, projection_sha, source_commit, project_version, phase, observation, cwd):
    """Caller supplies reviewed current-source pins, never a candidate-derived projection."""
    observation = Path(observation)
    paths = [
        observation.with_suffix(suffix)
        for suffix in (".stdout", ".stderr", ".exit.json", ".receipt.json")
    ]
    if any(path.exists() for path in paths):
        raise FileExistsError("Refusing existing artifact inspection output")
    command = [str(python), "-I", "-B", "-c", PROBE]
    result = subprocess.run(command, cwd=cwd, capture_output=True, check=False)
    # Save all actual child bytes and exit before JSON decoding, shape checks or assertions.
    save(paths[0], result.stdout)
    save(paths[1], result.stderr)
    save(paths[2], json.dumps({"command": command, "exit": result.returncode}).encode() + b"\n")
    if result.returncode:
        raise ValueError("Installed source SQL inspection failed; raw child output retained")
    value = json.loads(result.stdout)
    if value["driverImports"] or value["flags"] != {
        "isolated": 1,
        "noUserSite": 1,
        "dontWriteBytecode": True,
    }:
        raise ValueError("Inspector driver/lazy/isolation contract differs")
    if value["phase"] != phase:
        raise ValueError("Installed artifact phase differs")
    module = Path(value["module"])
    prefix = Path(value["prefix"]).resolve()
    if not module.is_relative_to(prefix) or module.parent.name != "oba_source_sql":
        raise ValueError("Inspector did not use the owned installed package")
    if (
        value["distributionName"] != "oba-native-source-sql"
        or value["distributionVersion"] != project_version
    ):
        raise ValueError("Installed distribution identity/version differs from declared project")
    if Path(value["distributionRoot"]).resolve() != module.parent:
        raise ValueError("Distribution package location differs from imported package root")
    direct = value["directUrl"]
    if direct is not None and direct.get("dir_info", {}).get("editable", False):
        raise ValueError("Editable installed source SQL is refused")
    projection = value["projection"].encode()
    if hashlib.sha256(projection).hexdigest() != projection_sha:
        raise ValueError("Installed artifact source projection is stale")
    if json.loads(projection)["sourceCommit"] != source_commit:
        raise ValueError("Installed artifact committed source differs")
    if (
        hashlib.sha256(value["manifest"].encode()).hexdigest()
        != json.loads(value["lock"])["manifestSha256"]
    ):
        raise ValueError("Installed manifest receipt differs")
    save(paths[3], json.dumps(value, ensure_ascii=True, indent=2).encode() + b"\n")
    return value
