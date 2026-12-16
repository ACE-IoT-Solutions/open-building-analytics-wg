"""Verify a frozen source-only packet without importing or running any upstream code."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PIN = "16b34032255f76fc4ff527c094c1b63f6f7085bd"
BASE = "b9de56c07fea7da4987202f4473b0ff86eefc70d"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def data(name: str) -> dict:
    return json.loads((HERE / name).read_text())


def check(repo: Path | None, custody: bool) -> dict:
    pins = data("source-pins.json")
    inventory = data("inventory.json")
    clusters = data("clusters.json")["clusters"]
    manifest = data("manifest.json")
    remaining = {r["id"] for r in inventory["remaining"]}
    authored = set(inventory["authoredAtBase"])
    assert pins["commit"] == inventory["upstreamCommit"] == PIN
    assert len(remaining) == 62 and len(authored) == 27 and not remaining & authored
    drafts = {
        json.loads(p.read_text())["registry"]["rule_id"]
        for p in (ROOT / "rules/openfdd/_generated").glob("*.json")
        if p.stem != "roles"
    }
    assert drafts == remaining | authored and len(drafts) == 89
    cluster_ids = [rid for cluster in clusters for rid in cluster["ids"]]
    assert set(cluster_ids) == remaining and len(cluster_ids) == 62
    assert len(clusters) == 57
    members = {m["path"]: m for m in pins["members"]}
    assert len(members) == 108
    for path, member in members.items():
        raw = (HERE / path).read_bytes()
        assert digest(raw) == member["sha256"], path
        assert len(raw) == member["bytes"], path
        if repo:
            original = subprocess.check_output(
                ["git", "-C", str(repo), "show", f"{PIN}:{member['sourcePath']}"]
            )
            assert original == raw, path
    lock = json.loads((ROOT / "spec/upstream/openfdd.lock.json").read_text())
    assert lock["commit"] == PIN
    for path, source in lock["files"].items():
        member = members.get("upstream/" + path)
        if member:
            assert member["sha256"] == source["sha256"], path
    sql_members = {
        m["sourcePath"]
        for m in members.values()
        if m["sourcePath"].startswith("sql/fdd/postgres/rules/")
    }
    assert len(sql_members) == 62
    sql_only = set()
    input_roles = data("upstream/sql/fdd/input_contract.json")["roles"]
    for item in inventory["remaining"]:
        contract = data(item["contract"])
        rid = contract["sourceRuleId"]
        assert rid == item["id"]
        original = json.loads(
            (ROOT / "rules/openfdd/_generated" / f"{rid.lower()}.json").read_text()
        )
        assert contract["registry"] == original["registry"]
        assert contract["notebookExplanatoryVariant"] == original["math"]
        source = contract["sqlPrimary"]
        sql = (HERE / "upstream" / source["path"]).read_bytes()
        assert digest(sql) == source["sha256"]
        assert source["end"] == len(sql.splitlines())
        assert source["path"] in sql_members
        executable = re.sub(r"--[^\n]*", "", sql.decode())
        references = sorted(
            role for role in input_roles if re.search(r"\b" + re.escape(role) + r"\b", executable)
        )
        assert references == contract["sqlReferencedRoles"]
        for lines in contract["sourceLines"].values():
            assert all(1 <= n <= source["end"] for n in lines)
        pandas = contract["pandasSource"]
        if pandas:
            for locator in [pandas["registration"], *pandas["functions"]]:
                src = (HERE / "upstream" / locator["path"]).read_text(encoding="utf-8-sig")
                assert 1 <= locator["start"] <= locator["end"] <= len(src.splitlines())
                ast.parse(src)  # Syntax only, never compile/import/execute.
            assert pandas["functions"], rid
        else:
            sql_only.add(rid)
    assert sql_only == {
        "AVG-ZONE-TEMP",
        "ZONE-COMFORT-PCT",
        "FAULT-ELAPSED-HOURS",
        "FAN-RUNTIME-HOURS",
        "UTIL-MONTHLY",
        "UTIL-INTERVAL",
    }
    for member in manifest["members"]:
        assert digest((HERE / member["path"]).read_bytes()) == member["sha256"], member["path"]
    actual = {
        p.relative_to(HERE).as_posix()
        for p in HERE.rglob("*")
        if p.is_file()
        and p.name not in {"manifest.json", "audit-receipt.json"}
        and "__pycache__" not in p.parts
    }
    assert actual == {m["path"] for m in manifest["members"]}
    custody_paths = ["rules", "packages", "conformance", "web", "spec", "scripts/sync_openfdd.py"]
    if custody:
        subprocess.run(
            ["git", "-C", str(ROOT), "diff", "--exit-code", BASE, "--", *custody_paths],
            check=True,
            capture_output=True,
        )
        untracked = subprocess.check_output(
            [
                "git",
                "-C",
                str(ROOT),
                "ls-files",
                "--others",
                "--exclude-standard",
                "--",
                *custody_paths,
            ]
        )
        assert not untracked, "Unexpected untracked runtime/card/vector files"
    return {
        "status": "passed-source-intake-only",
        "commit": PIN,
        "baseCommit": BASE,
        "sourceMembers": len(members),
        "sourceSqlTemplates": len(sql_members),
        "registryEntries": len(drafts),
        "existingAuthoredEntries": len(authored),
        "remainingContracts": len(remaining),
        "clusters": len(clusters),
        "remainingPandasRegistrations": len(remaining) - len(sql_only),
        "sqlOnlyAnalytics": len(sql_only),
        "originalGitBytesVerified": repo is not None,
        "frozenPacketMembers": len(manifest["members"]),
        "originalRuntimeCardsVectorsPreserved": True
        if custody
        else "not rechecked; frozen intake receipt records this check",
        "upstreamExecution": False,
        "databaseExecution": False,
        "nativeCandidateOrExpectedValues": False,
        "numericalDifferentialCoverage": "not executed; author independent inputs/expectations first",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, help="Read-only original Git-byte comparison")
    parser.add_argument(
        "--check-custody",
        action="store_true",
        help="Intake worktree only: compare runtime/card/vector trees with the original base",
    )
    args = parser.parse_args()
    print(json.dumps(check(args.repo, args.check_custody), indent=2))


if __name__ == "__main__":
    main()
