"""Replay the observed remote ZIP against the workflow's narrow upload exclusions."""

import gzip
import hashlib
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs/evidence/release-upload-scope-20261215/_generated"


def selection():
    workflow = (ROOT / ".github/workflows/release.yml").read_text()
    block = workflow.split("          path: |\n", 1)[1].split("          if-no-files-found:", 1)[0]
    lines = [line.strip() for line in block.splitlines() if line.strip()]
    assert lines[0] == "${{ runner.temp }}/oba-release/"
    prefix = "!${{ runner.temp }}/oba-release/"
    assert all(line.startswith(prefix) for line in lines[1:])
    return [line.removeprefix(prefix) for line in lines[1:]]


def selected(path, patterns):
    # The workflow uses only literal segments, single-segment *, and final **.
    # No generic fnmatch: its * also matches '/', unlike the action's glob grammar.
    return not any(
        re.fullmatch(re.escape(p).replace(r"\*\*", ".*").replace(r"\*", "[^/]*"), path)
        for p in patterns
    )


def test_actual_remote_member_selection():
    raw = gzip.decompress((EVIDENCE / "original-member-ledger.json.gz").read_bytes())
    proof = json.loads((EVIDENCE / "selection.json").read_text())
    assert hashlib.sha256(raw).hexdigest() == proof["memberLedgerSha256"]
    ledger = json.loads(raw)
    assert ledger["sha256"] == proof["originalZipSha256"]
    patterns = selection()
    assert patterns == proof["exclusions"]
    members = ledger["members"]
    kept = {m["path"] for m in members if selected(m["path"], patterns)}
    for kind, subset in (
        ("retained", [m for m in members if m["path"] in kept]),
        ("excluded", [m for m in members if m["path"] not in kept]),
    ):
        assert proof[kind] == {
            "members": len(subset),
            "bytes": sum(m["bytes"] for m in subset),
            "compressedBytes": sum(m["compressedBytes"] for m in subset),
        }
    byte_proof = json.loads((EVIDENCE / "protected-member-bytes.json").read_text())
    assert set(byte_proof["protectedMembersSha256"]) <= kept
    assert len(byte_proof["declaredChecksums"]) == 23
    for name, sha in byte_proof["declaredChecksums"].items():
        assert byte_proof["protectedMembersSha256"]["artifacts/" + name] == sha
    for receipt in byte_proof["rootReceipts"].values():
        for name, sha in receipt["artifacts"].items():
            assert byte_proof["declaredChecksums"][name] == sha
    artifacts = {m["path"] for m in members if m["path"].startswith("artifacts/")}
    assert len(artifacts) == 24  # 23 declared files plus SHA256SUMS, exact remote layout.
    assert artifacts <= kept
    assert len(proof["proofMembers"]) == 76
    assert set(proof["proofMembers"]) <= kept
    assert {
        "release.json",
        *(f"{lang}.json" for lang in ("python", "rust", "sql", "r", "axon", "cdl")),
    } <= kept
    removed = [m["path"] for m in members if m["path"] not in kept]
    assert all("/target/" in p for p in removed)
    assert not any(p.endswith((".log", "failure.json", "receipt.json")) for p in removed)
    # Every source, installed file, metadata byte and bundled oracle outside these
    # actual compiler directories remains in the normalized download layout.
    assert any("/venv/" in p and p.endswith("METADATA") for p in kept)
    assert any("/target/package/" in p and "/bundle/docs/evidence/" in p for p in kept)


@pytest.mark.parametrize("attempt", ["attempt-1", "attempt-2"])
def test_failure_and_custody_outputs_remain_selected(attempt):
    patterns = selection()
    base = f"work/rust/{attempt}"
    for name in (
        "failure.json",
        "logs/failed-build.log",
        "evidence/custody.json",
        "rust-build/extracted-core/tamper-missing.log",
        "rust-build/workspace/target/package/oba-rules-0.1.0/bundle/manifest.json",
        "rust-build/installed/bin/oba",
    ):
        assert selected(f"{base}/{name}", patterns)
    assert not selected(
        f"{base}/rust-build/extracted-core/consumer/target/debug/deps/test", patterns
    )
