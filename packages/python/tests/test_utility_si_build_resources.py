"""Data-only packaging regression; no SDK, backend or scientific evaluation."""

import json
from pathlib import Path
import runpy
import shutil


ROOT = Path(__file__).resolve().parents[3]
MODULE = Path("packages/python/src/open_building_analytics/utility_si")


def test_prior_import_bytecode_cannot_change_owned_artifact_members(tmp_path):
    module = tmp_path / MODULE
    shutil.copytree(
        ROOT / MODULE, module, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo")
    )
    contract = json.loads((module / "source/contract.json").read_bytes())
    refs = set(contract["localContracts"]) | set(contract["nativeIndex"]["files"])
    refs.add(contract["membershipManifest"]["path"])
    refs.update(ref["path"] for ref in contract["cards"].values())
    membership = json.loads((ROOT / contract["membershipManifest"]["path"]).read_bytes())
    for case in membership["cases"]:
        refs.update(case[field]["path"] for field in ("case", "request", "expected", "expectedSQL"))
    for name in refs:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, path)
    assemble = runpy.run_path(str(module / "build_resources.py"))["assemble"]
    package = tmp_path / "packages/python"
    before = assemble(package, tmp_path, True)
    cache = module / "__pycache__"
    cache.mkdir()
    (cache / "api.cpython-313.pyc").write_bytes(b"disposable cached bytecode")
    (module / "old.pyc").write_bytes(b"legacy adjacent bytecode")
    (module / "old.pyo").write_bytes(b"optimized bytecode")
    after = assemble(package, tmp_path, True)
    assert after == before
    members = json.loads(after["artifact.json"])["members"]
    assert "api.py" in members and "source/contract.json" in members
    assert not any("__pycache__" in name or name.endswith((".pyc", ".pyo")) for name in members)
