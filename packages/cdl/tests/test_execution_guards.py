"""Metadata-only binary identity and truthful failure-result controls."""

import pytest
from typing import Any
from packages.cdl.admission import validate_results
from packages.cdl.execution import verify_execution, preserve_binary
from packages.cdl import execution
from packages.cdl.provenance import file_sha, runtime_sources
from packages.cdl.transport import InputError


def identity(package, binary, mode="locked-cargo"):
    return {
        "mode": mode,
        "binary": str(binary),
        "sha256": file_sha(binary),
        "sources": runtime_sources(package),
    }


def test_binary_changed_after_execution_is_rejected(tmp_path):
    binary = tmp_path / "binary"
    binary.write_bytes(b"first executable identity")
    value = {"_execution": identity(execution.PACKAGE, binary)}
    binary.write_bytes(b"changed executable identity")
    with pytest.raises(InputError) as error:
        verify_execution(value)
    assert error.value.record["code"] == "runtime_changed"


def test_runtime_source_changed_after_execution_is_rejected(tmp_path, monkeypatch):
    package = tmp_path / "package"
    package.mkdir()
    source = package / "driver.py"
    source.write_text("before\n")
    binary = tmp_path / "binary"
    binary.write_bytes(b"stable executable identity")
    value = {"_execution": identity(package, binary)}
    monkeypatch.setattr(execution, "PACKAGE", package)
    source.write_text("after\n")
    with pytest.raises(InputError) as error:
        verify_execution(value)
    assert error.value.record["code"] == "source_changed"


def test_debug_identity_is_never_canonical(tmp_path):
    binary = tmp_path / "binary"
    binary.write_bytes(b"explicit debug fixture")
    value = {"_execution": identity(execution.PACKAGE, binary, "debug")}
    with pytest.raises(InputError) as error:
        verify_execution(value)
    assert error.value.record["code"] == "unverifiable_runtime"
    verify_execution(value, canonical=False)


@pytest.mark.parametrize("kind", ["pass", "failed", "unsupported"])
def test_complete_truthful_negative_evidence_is_retained(kind):
    requested = [{"ruleId": "metadata.rule", "caseId": "one"}]
    row: dict[str, Any] = dict(requested[0])
    if kind == "unsupported":
        row["unsupported"] = "explicit profile refusal"
    else:
        row.update(pass_=kind == "pass")
        row["pass"] = row.pop("pass_")
        row["differences"] = [] if kind == "pass" else ["literal mismatch marker"]
    result = {
        "cases": [row],
        "failed": int(kind == "failed"),
        "unsupported": int(kind == "unsupported"),
        "implementationVersion": "fixture",
        "runtimeVersion": "metadata only",
    }
    assert validate_results(requested, result) == (
        int(kind == "failed"),
        int(kind == "unsupported"),
    )


def test_custody_keeps_identical_bytes_when_later_target_is_rebuilt(tmp_path):
    producer = tmp_path / "cargo-produced"
    producer.write_bytes(b"literal executable-byte fixture, not an actual native program")
    archive = tmp_path / "archive"
    archive.mkdir()
    saved, expected_sha = preserve_binary(producer, archive)
    assert saved.read_bytes() == producer.read_bytes()
    producer.write_bytes(b"later independent target rebuild")
    assert file_sha(saved) == expected_sha
    assert file_sha(producer) != expected_sha
