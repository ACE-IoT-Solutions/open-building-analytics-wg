"""Upstream parsing and drift checks never execute upstream Python code."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location("sync_openfdd", ROOT / "scripts/sync_openfdd.py")
assert spec and spec.loader
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


def test_math_ast_records_dynamic_expressions_without_execution(tmp_path):
    marker = tmp_path / "unexpected-execution"
    source = f'R("TEST", __import__("pathlib").Path({str(marker)!r}).touch(), "x>1", [])'
    result = sync.math_entries(source.encode())
    assert "sourceExpression" in result["TEST"]["why"]
    assert not marker.exists()


def test_check_detects_tampered_generated_data(tmp_path, monkeypatch):
    monkeypatch.setattr(sync, "ROOT", tmp_path)
    data = {"commit": "abcdef", "rules": {"X": {"parameters": {}}}, "math": {}, "roles": {}}
    sync.emit(data, check=False)
    sync.emit(data, check=True)
    (tmp_path / "rules/openfdd/_generated/x.json").write_text("{}")
    with pytest.raises(ValueError, match="Stale generated data: x.json"):
        sync.emit(data, check=True)


def test_diff_reports_parameter_default_and_role_changes(tmp_path, monkeypatch):
    monkeypatch.setattr(sync, "ROOT", tmp_path)
    old = {
        "commit": "a",
        "rules": {"X": {"parameters": {"limit": {"default": 1}}}},
        "math": {},
        "roles": {"roles": [{"role": "pressure", "unit": "Pa"}]},
    }
    new = {
        "commit": "b",
        "rules": {"X": {"parameters": {"limit": {"default": 2}}}, "Y": {}},
        "math": {},
        "roles": {"roles": [{"role": "pressure", "unit": "kPa"}]},
    }
    report = tmp_path / "drift.md"
    sync.diff(old, new, report)
    content = report.read_text()
    assert 'Parameter `limit`: `{"default": 1}` → `{"default": 2}`' in content
    assert "Added `Y`" in content
    assert "Changed `pressure`" in content
