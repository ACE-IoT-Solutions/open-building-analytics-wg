"""Source/unit-development fixtures only: no installed SDK or production admission claim."""

from contextlib import contextmanager
from functools import lru_cache
import hashlib
import subprocess
import sys
import tempfile
import json
import os
from pathlib import Path
import struct

import pytest

from open_building_analytics import chilled_water
from open_building_analytics.chilled_water import gate
from open_building_analytics.chilled_water.errors import ChilledWaterError
from open_building_analytics.chilled_water.native import conversion

ROOT = Path(__file__).resolve().parents[3]
PACKET = ROOT / "docs/evidence/chw1-public-contract-proposal-20261216/_generated"


@lru_cache(maxsize=1)
def metadata():
    # Cache only the owned fixture directory; every native preflight rechecks its bytes.
    base = Path(tempfile.mkdtemp(prefix="oba-chw1-py-development-"))
    destination = base / "positive"
    command = [
        sys.executable,
        str(ROOT / "scripts/chilled_water/prepare_resources.py"),
        "--fixture-root",
        str(destination),
    ]
    result = subprocess.run(command, capture_output=True, check=False)
    (base / "preparation.stdout").write_bytes(result.stdout)
    (base / "preparation.stderr").write_bytes(result.stderr)
    assert result.returncode == 0, str(base)
    return destination


@lru_cache(maxsize=1)
def prototype_metadata():
    """Keep the historical v3 root separate from the registered full card."""
    destination = metadata().parent / "prototype-v3"
    script = ROOT / "scripts/chilled_water/prepare_resources.py"
    subprocess.run(
        [sys.executable, str(script), "--prototype-root", str(destination)],
        check=True,
        capture_output=True,
    )
    return destination


@lru_cache(maxsize=1)
def legacy_metadata():
    destination = metadata().parent / "prior-v2-closure"
    index = json.loads(
        (
            ROOT
            / "docs/evidence/chw1-public-facade-development-20261216/_generated/history-v2/authority-index.json"
        ).read_bytes()
    )
    for item in index["files"]:
        body = (prototype_metadata() / item["path"]).read_bytes()
        assert hashlib.sha256(body).hexdigest() == item["sha256"]
        path = destination / item["path"]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    ledger = json.loads(
        (
            ROOT / "docs/evidence/chw1-public-facade-development-20261216/fixture-ledger-v2.json"
        ).read_bytes()
    )
    for name, digest in ledger["threePostimages"].items():
        body = (prototype_metadata() / name).read_bytes()
        assert hashlib.sha256(body).hexdigest() == digest
        path = destination / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    return destination


def keep(scope, name, value):
    destination = os.environ.get("OBA_CHW_PUBLIC_ACTUAL")
    if destination:
        path = Path(destination) / scope / (name + ".json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def evaluate(raw):
    try:
        return chilled_water.evaluate_exact(chilled_water.RULE, raw)
    except ChilledWaterError as error:
        return error.envelope()


@contextmanager
def positive(monkeypatch):
    # Ordinary physical metadata; test-only root selection hook is explicitly not SDK proof.
    with monkeypatch.context() as context:
        context.setattr(gate, "_roots", lambda: metadata())
        yield


def test_registered_unavailable_lab_metadata_before_poison(monkeypatch, tmp_path):
    from scripts.chilled_water.admission import unavailable_bytes

    for name, body in unavailable_bytes(ROOT).items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    # Source-unit lab reader, distinct from retained actual unavailable SDK proof.
    monkeypatch.setattr(gate, "_roots", lambda: tmp_path)

    class Poison:
        def __str__(self):
            raise AssertionError("payload touched")

    for selector in [chilled_water.RULE, "wrong"]:
        with pytest.raises(ChilledWaterError) as caught:
            chilled_water.evaluate_exact(selector, Poison())
        assert caught.value.code == "profile_unavailable"
    keep(
        "preaccess",
        "registered-unavailable-lab",
        {"code": "profile_unavailable", "payloadOperations": 0},
    )


def test_positive_selector_before_poison(monkeypatch):
    with positive(monkeypatch):
        with pytest.raises(ChilledWaterError) as caught:
            chilled_water.evaluate_exact("wrong", object())
        assert caught.value.code == "rule_identity"
    keep("preaccess", "qualified-selector", {"code": "rule_identity", "payloadOperations": 0})


def test_missing_installed_bundle_inside_checkout_never_borrows(monkeypatch, tmp_path):
    (tmp_path / "spec").mkdir()
    (tmp_path / "spec/VERSION").write_text("0.6.0\n")
    module = (
        tmp_path
        / ".venv/lib/python3.13/site-packages/open_building_analytics/chilled_water/gate.py"
    )
    module.parent.mkdir(parents=True)
    module.write_text("# physical layout only\n")
    monkeypatch.setattr(gate, "__file__", str(module))
    with pytest.raises(ChilledWaterError) as caught:
        chilled_water.evaluate_exact("wrong", object())
    assert caught.value.code == "profile_unavailable"
    keep(
        "preaccess",
        "missing-installed-bundle-under-checkout",
        {
            "code": "profile_unavailable",
            "payloadOperations": 0,
            "scope": "source-layout test; not an installed wheel",
        },
    )


def test_all66_complete_source_projections(monkeypatch):
    index = json.loads((PACKET / "projected-source-index.json").read_bytes())
    assert len(index["records"]) == 66
    with positive(monkeypatch):
        for case in index["records"]:
            folder = PACKET / "projected-source-corpus" / case["caseId"]
            actual = evaluate((folder / "request.json").read_bytes())
            keep("source66", case["caseId"], actual)
            assert actual == json.loads((folder / "expected.json").read_bytes()), case["caseId"]


def test_all29_transport_bound_controls(monkeypatch):
    index = json.loads((PACKET / "public-controls-index.json").read_bytes())
    assert len(index["records"]) == 29
    with positive(monkeypatch):
        for case in index["records"]:
            folder = PACKET / "public-controls" / case["id"]
            wanted = json.loads((folder / "expected.json").read_bytes())
            actual = evaluate((folder / "request.bin").read_bytes())
            keep("transport29", case["id"], actual)
            if wanted["error"]:
                assert {key: actual["error"][key] for key in ["code", "path"]} == wanted["error"], (
                    case["id"]
                )
            else:
                assert "error" not in actual, case["id"]
                if projection := wanted["sourceOracleProjection"]:
                    original = (
                        ROOT
                        / "docs/evidence/chw1-private-native-20261216/_generated/source-observations"
                        / projection["originalCaseId"]
                        / "actual-original-source.json"
                    )
                    expected = json.loads(original.read_bytes())["rows"]
                    assert len(expected) == 1
                    assert actual["aggregate"] == expected[0], case["id"]


def test_all5_batch_controls(monkeypatch):
    index = json.loads((PACKET / "batch-controls-index.json").read_bytes())
    assert len(index["records"]) == 5
    with positive(monkeypatch):
        for case in index["records"]:
            folder = PACKET / "batch-controls" / case["id"]
            wanted = json.loads((folder / "expected.json").read_bytes())
            actual = evaluate((folder / "request.json").read_bytes())
            keep("batch5", case["id"], actual)
            if wanted["error"]:
                assert {key: actual["error"][key] for key in ["code", "path"]} == wanted["error"], (
                    case["id"]
                )
            else:
                assert actual == wanted["fullExpected"], case["id"]


def test_all12_independent_conversion_bits():
    hand = json.loads((PACKET / "conversion-hand.json").read_bytes())
    assert len(hand["records"]) == 12
    for case in hand["records"]:
        value = struct.unpack(">d", bytes.fromhex(case["inputBinary64Hex"]))[0]
        role = {
            "temperature": "supply_chilled_water_temperature",
            "flow": "chilled_water_volume_flow_rate",
            "power": "chiller_electric_power",
        }.get(case["operation"])
        if role is None:
            actual = value
        elif case["expectedError"]:
            with pytest.raises(ChilledWaterError) as caught:
                conversion(value, role, "/original-cell")
            assert caught.value.code == case["expectedError"]
            keep("conversion12", case["id"], {"code": caught.value.code, "path": caught.value.path})
            continue
        else:
            actual = conversion(value, role, "/original-cell")
        bits = struct.pack(">d", actual).hex()
        keep("conversion12", case["id"], {"sourceBinary64Hex": bits})
        assert bits == case["expectedSourceBinary64Hex"], case["id"]


def test_private_physical_metadata_negatives_before_selector(monkeypatch, tmp_path):
    import shutil

    root = tmp_path / "metadata"
    shutil.copytree(metadata(), root)
    card = root / "rules/openfdd/chw-1/card.yaml"
    manifest = root / "spec/evaluation-profiles/_generated/chw1-aggregate-v1.json"
    registry = root / "spec/evaluation-profiles/registry.json"
    controls = [
        ("card-status-nim", card, "nim"),
        ("manifest-whitespace-stale", manifest, "whitespace"),
        ("registry-missing-profile", registry, "registry"),
        ("registry-extra-root-field", registry, "extra"),
        ("missing-original-notes", root / "rules/openfdd/chw-1/notes.md", "missing"),
        (
            "missing-original-figure",
            root / "rules/openfdd/chw-1/figures/source-flow.json",
            "missing",
        ),
        ("card-whitespace-stale", card, "whitespace"),
        (
            "missing-science-helper-resource",
            root / "packages/python/src/open_building_analytics/_chw1_candidate/engine.py",
            "missing",
        ),
    ]
    with monkeypatch.context() as context:
        context.setattr(gate, "_roots", lambda: root)
        for name, path, change in controls:
            before = path.read_bytes()
            if change == "missing":
                path.unlink()
            elif change == "whitespace":
                path.write_bytes(b" " + before)
                assert json.loads(path.read_bytes()) == json.loads(before)
            else:
                value = json.loads(before)
                if change == "nim":
                    value["implementations"]["python"]["profiles"][chilled_water.PROFILE][
                        "status"
                    ] = "not_implemented"
                elif change == "extra":
                    value["unexpected"] = True
                else:
                    del value["profiles"][chilled_water.PROFILE]
                path.write_text(json.dumps(value))
            try:
                with pytest.raises(ChilledWaterError) as caught:
                    chilled_water.evaluate_exact("wrong", object())
                assert caught.value.code == "profile_unavailable", name
                keep("metadata7", name, caught.value.envelope())
            finally:
                path.write_bytes(before)


def test_owned_bundle_root_boundaries(monkeypatch, tmp_path):
    checkout = tmp_path / "checkout"
    module = checkout / "packages/python/src/open_building_analytics/chilled_water/gate.py"
    module.parent.mkdir(parents=True)
    module.write_text("# source layout witness only\n")
    (checkout / "spec").mkdir()
    (checkout / "spec/VERSION").write_text("0.6.0\n")
    monkeypatch.setattr(gate, "__file__", str(module))
    bundle = module.parent / "bundle"
    for name, target in [
        ("external-bundle-symlink", metadata()),
        ("dangling-bundle-symlink", tmp_path / "missing"),
    ]:
        bundle.symlink_to(target, target_is_directory=True)
        try:
            with pytest.raises(ValueError):
                gate._roots()
            with pytest.raises(ChilledWaterError) as caught:
                chilled_water.evaluate_exact("wrong", object())
            assert caught.value.code == "profile_unavailable"
            keep("roots3", name, caught.value.envelope())
        finally:
            bundle.unlink()
    bundle.mkdir()
    assert gate._roots() == bundle
    with pytest.raises(ChilledWaterError) as caught:
        chilled_water.evaluate_exact("wrong", object())
    assert caught.value.code == "profile_unavailable"
    keep("roots3", "present-incomplete-bundle-no-dev-fallback", caught.value.envelope())


def test_amended_role_closure_gate_only(monkeypatch):
    with positive(monkeypatch):
        chilled_water.preflight(chilled_water.RULE)
    old = legacy_metadata()
    with monkeypatch.context() as context:
        context.setattr(gate, "_roots", lambda: old)
        with pytest.raises(ChilledWaterError) as caught:
            chilled_water.evaluate_exact("wrong", object())
        assert caught.value.code == "profile_unavailable"
    keep(
        "role-v3-gate",
        "current-positive-old-unavailable",
        {
            "currentRole": "chilled_water_screening_pump_command",
            "currentAuthorityFiles": 779,
            "priorClosureCode": "profile_unavailable",
            "scientificEvaluations": 0,
            "scope": "Gate-only amendment proof; historical66science results remainv2",
        },
    )
