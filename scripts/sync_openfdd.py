"""Read pinned Open-FDD data without executing any upstream code."""

from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import yaml

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "spec/upstream/openfdd.lock.json"


def git(repo: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo), *args])


def read(repo: Path, commit: str, path: str) -> bytes:
    return git(repo, "show", f"{commit}:{path}")


def math_entries(source: bytes) -> dict:
    """Extract literal R(...) arguments using AST only; never import the module."""
    entries = {}
    names = ("why", "eq", "where", "note", "piecewise", "kind", "name")
    for node in ast.parse(source).body:
        if not isinstance(node, ast.Expr) or not isinstance(node.value, ast.Call):
            continue
        call = node.value
        if not isinstance(call.func, ast.Name) or call.func.id != "R":
            continue
        rid = ast.literal_eval(call.args[0])
        values = {}
        for key, arg in zip(names, call.args[1:]):
            try:
                values[key] = ast.literal_eval(arg)
            except (ValueError, TypeError):
                values[key] = {"sourceExpression": ast.unparse(arg)}
        for kw in call.keywords:
            try:
                values[kw.arg] = ast.literal_eval(kw.value)
            except (ValueError, TypeError):
                values[kw.arg] = {"sourceExpression": ast.unparse(kw.value)}
        entries[rid] = values
    return entries


def snapshot(repo: Path, commit: str, lock: dict | None = None) -> dict:
    paths = json.loads(LOCK.read_text())["files"]
    available = set(git(repo, "ls-tree", "-r", "--name-only", commit).decode().splitlines())
    content = {path: read(repo, commit, path) for path in paths if path in available}
    if lock and set(content) != set(paths):
        raise ValueError("Pinned snapshot is missing required files")
    if lock:
        for path, b in content.items():
            if hashlib.sha256(b).hexdigest() != lock["files"][path]["sha256"]:
                raise ValueError(f"Pinned hash mismatch: {path}")
    math = {}
    for part in "abc":
        math.update(math_entries(content.get(f"open_fdd/notebook/rule_math_{part}.py", b"")))
    registry = yaml.safe_load(content["sql/fdd/registry.yaml"])["rules"]
    roles = json.loads(content["roles/openfdd-roles.json"])
    return {
        "commit": git(repo, "rev-parse", commit).decode().strip(),
        "rules": {r["rule_id"]: r for r in registry},
        "roles": roles,
        "math": math,
    }


def emit(data: dict, check: bool) -> None:
    target = ROOT / "rules/openfdd/_generated"
    expected = {}
    for rid, rule in data["rules"].items():
        draft = {
            "generated": True,
            "status": "draft",
            "upstreamCommit": data["commit"],
            "registry": rule,
            "math": data["math"].get(rid),
        }
        expected[f"{rid.lower()}.json"] = json.dumps(draft, indent=2, sort_keys=True) + "\n"
    expected["roles.json"] = json.dumps(data["roles"], indent=2, sort_keys=True) + "\n"
    existing = {p.name: p.read_text() for p in target.glob("*.json")}
    if check:
        if expected != existing:
            stale = sorted(
                k for k in expected.keys() | existing.keys() if expected.get(k) != existing.get(k)
            )
            raise ValueError("Stale generated data: " + ", ".join(stale))
    else:
        target.mkdir(parents=True, exist_ok=True)
        for name in existing.keys() - expected.keys():
            (target / name).unlink()
        for name, text in expected.items():
            (target / name).write_text(text)
    print(f"{'Checked' if check else 'Generated'} {len(data['rules'])} upstream drafts")


def diff(old: dict, new: dict, out: Path) -> None:
    lines = ["# Open-FDD drift", "", f"From `{old['commit']}` to `{new['commit']}`.", ""]
    for section in ("rules", "math"):
        a, b = old[section], new[section]
        lines += [f"## {section.title()}", ""]
        for key in sorted(a.keys() | b.keys()):
            if key not in a:
                lines.append(f"- Added `{key}`")
            elif key not in b:
                lines.append(f"- Removed `{key}`")
            elif a[key] != b[key]:
                fields = sorted(
                    k for k in a[key].keys() | b[key].keys() if a[key].get(k) != b[key].get(k)
                )
                lines.append(f"- Changed `{key}`: {', '.join(fields)}")
                for name in sorted(
                    a[key].get("parameters", {}).keys() | b[key].get("parameters", {}).keys()
                ):
                    before = a[key].get("parameters", {}).get(name)
                    after = b[key].get("parameters", {}).get(name)
                    if before != after:
                        lines.append(
                            f"  - Parameter `{name}`: `{json.dumps(before, sort_keys=True)}` → `{json.dumps(after, sort_keys=True)}`"
                        )

    a = {r["role"]: r for r in old["roles"]["roles"]}
    b = {r["role"]: r for r in new["roles"]["roles"]}
    lines += ["", "## Roles", ""]
    for key in sorted(a.keys() | b.keys()):
        if a.get(key) != b.get(key):
            state = "Added" if key not in a else "Removed" if key not in b else "Changed"
            lines.append(f"- {state} `{key}`")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print(out.relative_to(ROOT) if out.is_relative_to(ROOT) else out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--diff", metavar="NEW_COMMIT")
    parser.add_argument("--from", dest="old_commit", help="Override drift baseline, e.g. v5.0.23")
    parser.add_argument("--repo", type=Path, help="Existing checkout (read-only)")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    lock = json.loads(LOCK.read_text())
    with tempfile.TemporaryDirectory(prefix="oba-upstream-") as temp:
        repo = args.repo or Path(temp)
        if args.repo is None:
            subprocess.run(
                [
                    "git",
                    "clone",
                    "--filter=blob:none",
                    "--no-checkout",
                    lock["repository"],
                    str(repo),
                ],
                check=True,
            )
        old = snapshot(repo, args.old_commit or lock["commit"], None if args.old_commit else lock)
        if args.diff:
            new = snapshot(repo, args.diff)
            out = args.out or ROOT / f"docs/evidence/openfdd-drift-{dt.date.today()}.md"
            diff(old, new, out)
        else:
            emit(old, args.check)


if __name__ == "__main__":
    main()
