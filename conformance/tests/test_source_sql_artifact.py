"""Metadata-only closed payload controls; no candidate kernels, SQL or drivers."""

import importlib.util
import json
from pathlib import Path
import sys
import types
from typing import Any

import pytest

ROOT = Path(__file__).parents[2]
SOURCE = ROOT / "packages/sql"
WITNESS = ROOT / "docs/plans/source-sql-admission-20261218/_generated"


def module(name):
    namespace = "_source_metadata_test"
    if namespace not in sys.modules:
        package = types.ModuleType(namespace)
        package.__path__ = [str(SOURCE)]
        sys.modules[namespace] = package
    spec = importlib.util.spec_from_file_location(namespace + "." + name, SOURCE / (name + ".py"))
    assert spec is not None and spec.loader is not None
    result = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = result
    spec.loader.exec_module(result)
    return result


LAYOUT = module("source_layout")
ARTIFACT = module("source_artifact")


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json.dumps(value, ensure_ascii=True, indent=2).encode() + b"\n")


def seal(base, phase=None):
    files = ARTIFACT.closed_files(base, {"_artifact.json", "artifact_lock.json"})
    value = {"files": files}
    if phase is not None:
        value["phase"] = phase
    write(base / "_artifact.json", value)
    write(
        base / "artifact_lock.json",
        {"manifestSha256": ARTIFACT.digest((base / "_artifact.json").read_bytes())},
    )


def fixture(tmp_path, phase):
    base = tmp_path / "package"
    base.mkdir()
    (base / "fixture.py").write_bytes(b'"""No executable screening logic."""\n')
    projection: dict[str, Any] = {
        "version": 1,
        "controls": {},
        "sourceCommit": "a" * 40,
        "sourceFiles": {"fixture.py": ARTIFACT.digest((base / "fixture.py").read_bytes())},
        "payload": {"fixture.py": "fixture.py"},
        "resources": {},
        "cards": {},
        "authority": {},
    }
    pins = {}
    for selected in LAYOUT.IDS:
        origin = "rules/openfdd/" + selected[8:] + "/card.yaml"
        before = (WITNESS / "before" / origin).read_bytes()
        after = (WITNESS / "after" / origin).read_bytes()
        raw = before if phase == "default" else after
        canonical = "rules/openfdd/" + selected[8:] + "/card.yaml"
        witness = "docs/plans/source-sql-admission-20261218/_generated/"
        before_path, after_path = witness + "before/" + canonical, witness + "after/" + canonical
        projection["cards"][selected] = {
            "source": canonical,
            "path": LAYOUT.PATHS[selected],
            "before": before_path,
            "proposed": after_path,
            "images": {
                "default": ARTIFACT.digest(before),
                "private-positive": ARTIFACT.digest(after),
                "production": ARTIFACT.digest(after),
            },
        }
        projection["sourceFiles"].update(
            {
                canonical: ARTIFACT.digest(after if phase == "production" else before),
                before_path: ARTIFACT.digest(before),
                after_path: ARTIFACT.digest(after),
            }
        )
        path = base / "cards" / (selected + ".json")
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(raw)
        pins[selected] = ARTIFACT.digest(raw)
        slug = selected[8:]
        if slug in LAYOUT.SCHEDULE:
            path = base / "schedule_runtime/cards" / (slug + ".json")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
    write(base / "_card_pins.json", pins)
    write(base / "source-projection.json", projection)
    write(
        base / "source-provenance.json",
        {
            "sourceCommit": projection["sourceCommit"],
            "projectionSha256": ARTIFACT.digest((base / "source-projection.json").read_bytes()),
            "sourceFiles": projection["sourceFiles"],
            "authority": {},
            "phase": phase,
            "privateFixture": phase == "private-positive",
            "production": phase == "production",
        },
    )
    seal(base / "schedule_runtime")
    seal(base, phase)
    return base


@pytest.mark.parametrize("phase", LAYOUT.PHASES)
def test_exact_phase(tmp_path, phase):
    assert ARTIFACT.verify(fixture(tmp_path, phase))["phase"] == phase


@pytest.mark.parametrize(
    "mutation",
    (
        "changed-source",
        "extra-source",
        "missing-source",
        "nested-card",
        "verified",
        "wrong-notes",
        "foreign-capability",
        "extra-lock",
        "wrong-projection",
        "private-label",
    ),
)
def test_resigned_unknown_changes_are_refused(tmp_path, mutation):
    base = fixture(tmp_path, "production")
    if mutation == "changed-source":
        (base / "fixture.py").write_bytes(b"changed")
    elif mutation == "extra-source":
        (base / "extra.py").write_bytes(b"extra")
    elif mutation == "missing-source":
        (base / "fixture.py").unlink()
    elif mutation == "nested-card":
        (base / "schedule_runtime/cards/sched-1.json").write_bytes(b"{}")
    elif mutation in ("verified", "wrong-notes", "foreign-capability"):
        path = base / "cards/openfdd.econ-1.json"
        value = json.loads(path.read_bytes())
        if mutation == "verified":
            value["implementations"]["sql"]["status"] = "verified"
        elif mutation == "wrong-notes":
            value["implementations"]["sql"]["notes"] = "forged"
        else:
            value["implementations"]["python"]["notes"] = "forged"
        write(path, value)
        pins = json.loads((base / "_card_pins.json").read_bytes())
        pins["openfdd.econ-1"] = ARTIFACT.digest(path.read_bytes())
        write(base / "_card_pins.json", pins)
    elif mutation == "extra-lock":
        write(base / "nested/artifact_lock.json", {})
    elif mutation == "wrong-projection":
        write(base / "source-projection.json", {})
    else:
        value = json.loads((base / "source-provenance.json").read_bytes())
        value["privateFixture"] = True
        write(base / "source-provenance.json", value)
    seal(base / "schedule_runtime")
    seal(base, "production")
    expected_errors: tuple[type[Exception], ...] = (ValueError, OSError, KeyError)
    with pytest.raises(expected_errors):
        ARTIFACT.verify(base)


def test_inspector_preserves_child_bytes_before_json_failure(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location(
        "_source_inspector_test", SOURCE / "harness/source_artifact.py"
    )
    assert spec is not None and spec.loader is not None
    inspector = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(inspector)
    observed = types.SimpleNamespace(returncode=0, stdout=b"{malformed", stderr=b"raw diagnostic")
    monkeypatch.setattr(inspector.subprocess, "run", lambda *args, **kwargs: observed)
    prefix = tmp_path / "inspection"
    with pytest.raises(ValueError):
        inspector.inspect(
            "owned-python",
            projection_sha="a" * 64,
            source_commit="b" * 40,
            project_version="0.1.0",
            phase="production",
            observation=prefix,
            cwd=tmp_path,
        )
    assert prefix.with_suffix(".stdout").read_bytes() == observed.stdout
    assert prefix.with_suffix(".stderr").read_bytes() == observed.stderr
    record = json.loads(prefix.with_suffix(".exit.json").read_bytes())
    assert record["exit"] == 0
    assert record["command"][1:3] == ["-I", "-B"]
    assert not prefix.with_suffix(".receipt.json").exists()


@pytest.mark.parametrize(
    "field,value",
    (
        ("distributionName", "foreign-package"),
        ("distributionVersion", "0.0.0"),
        ("distributionRoot", "/wrong/package"),
    ),
)
def test_inspector_refuses_wrong_distribution_metadata(tmp_path, monkeypatch, field, value):
    spec = importlib.util.spec_from_file_location(
        "_source_identity_test", SOURCE / "harness/source_artifact.py"
    )
    assert spec is not None and spec.loader is not None
    inspector = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(inspector)
    package = tmp_path / "owned-env/lib/oba_source_sql"
    record = {
        "module": str(package / "source_artifact.py"),
        "prefix": str(tmp_path / "owned-env"),
        "phase": "production",
        "driverImports": [],
        "flags": {"isolated": 1, "noUserSite": 1, "dontWriteBytecode": True},
        "distributionName": "oba-native-source-sql",
        "distributionVersion": "0.1.0",
        "distributionRoot": str(package),
    }
    record[field] = value
    observed = types.SimpleNamespace(returncode=0, stdout=json.dumps(record).encode(), stderr=b"")
    monkeypatch.setattr(inspector.subprocess, "run", lambda *args, **kwargs: observed)
    prefix = tmp_path / "inspection"
    with pytest.raises(ValueError):
        inspector.inspect(
            "owned-python",
            projection_sha="a" * 64,
            source_commit="b" * 40,
            project_version="0.1.0",
            phase="production",
            observation=prefix,
            cwd=tmp_path,
        )
    assert prefix.with_suffix(".stdout").read_bytes() == observed.stdout
    assert prefix.with_suffix(".exit.json").exists()
    assert not prefix.with_suffix(".receipt.json").exists()


@pytest.mark.parametrize(
    "start,target", (("private-positive", "production"), ("production", "private-positive"))
)
def test_consistent_phase_relabelling_retains_canonical_source(tmp_path, start, target):
    base = fixture(tmp_path, start)
    value = json.loads((base / "source-provenance.json").read_bytes())
    value.update(
        phase=target, production=target == "production", privateFixture=target == "private-positive"
    )
    write(base / "source-provenance.json", value)
    seal(base, target)
    with pytest.raises(ValueError, match="canonical card source phase"):
        ARTIFACT.verify(base)


@pytest.mark.parametrize(
    "mutation", ("source-alias", "private-image", "before-witness", "after-witness")
)
def test_resigned_lineage_cannot_change_card_source_mapping(tmp_path, mutation):
    phase = "default" if mutation == "before-witness" else "production"
    base = fixture(tmp_path, phase)
    projection = json.loads((base / "source-projection.json").read_bytes())
    row = projection["cards"]["openfdd.econ-1"]
    if mutation == "source-alias":
        row["source"] = "forged/source-card.yaml"
        projection["sourceFiles"][row["source"]] = row["images"]["production"]
    elif mutation == "private-image":
        row["images"]["private-positive"] = "0" * 64
    elif mutation == "before-witness":
        projection["sourceFiles"][row["before"]] = "0" * 64
    else:
        projection["sourceFiles"][row["proposed"]] = "0" * 64
    write(base / "source-projection.json", projection)
    value = json.loads((base / "source-provenance.json").read_bytes())
    value.update(
        projectionSha256=ARTIFACT.digest((base / "source-projection.json").read_bytes()),
        sourceFiles=projection["sourceFiles"],
    )
    write(base / "source-provenance.json", value)
    seal(base, phase)
    with pytest.raises(
        ValueError, match="lineage path|phase-image consistency|independent witness"
    ):
        ARTIFACT.verify(base)
