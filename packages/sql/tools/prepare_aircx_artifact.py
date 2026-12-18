"""Exclusive source-only AIRCx artifacts from committed native code and pinned DATA."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

AUTHORITY = "cf7b67e80938a7cc7fde54a1bb944213ca13bf97"
PREFIX = "packages/sql/aircx/"


def raw(root, source, path):
    return subprocess.check_output(["git", "show", source + ":" + path], cwd=root)


def names(root, source, prefix):
    return subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", source, "--", prefix],
        cwd=root,
        text=True,
    ).splitlines()


def sha(value):
    return hashlib.sha256(value).hexdigest()


def encoded(value):
    return json.dumps(value, indent=2, ensure_ascii=True, allow_nan=False).encode() + b"\n"


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(value)


def member(text, key):
    decoder = json.JSONDecoder()
    at = 0
    while text[at].isspace():
        at += 1
    if text[at] != "{":
        raise ValueError("Owned object required")
    at += 1
    while True:
        while text[at].isspace() or text[at] == ",":
            at += 1
        if text[at] == "}":
            raise ValueError("Missing owned member: " + key)
        name, at = decoder.raw_decode(text, at)
        while text[at].isspace():
            at += 1
        if text[at] != ":":
            raise ValueError("Owned separator required")
        at += 1
        while text[at].isspace():
            at += 1
        start = at
        value, at = decoder.raw_decode(text, at)
        if name == key:
            return start, at, value


def card(body, condition, phase):
    text = body.decode("utf-8")
    start, finish, _ = member(text, "implementations")
    left, right, cap = member(text[start:finish], "sql")
    if cap["status"] != "not_implemented" or cap["path"] is not None:
        raise ValueError("Original SQL capability must remain NIM")
    if phase == "default":
        return body
    after = dict(cap, status="implemented", path=PREFIX + "rules/" + condition[6:] + ".sql")
    begin, end = start + left, start + right
    replacement = json.dumps(after, ensure_ascii=True, separators=(",", ":"))
    result = (text[:begin] + replacement + text[end:]).encode("utf-8")
    before_value, after_value = json.loads(body), json.loads(result)
    after_value["implementations"]["sql"] = before_value["implementations"]["sql"]
    if after_value != before_value:
        raise ValueError("Private capability delta escaped its exact SQL value")
    return result


def prepare(root, source, out, phase) -> dict[str, Any]:
    root = root.resolve()
    sys.path.insert(0, str(root))
    source = subprocess.check_output(
        ["git", "rev-parse", source + "^{commit}"],
        cwd=root,
        text=True,
    ).strip()
    out.mkdir()
    package = out / "source/aircx"
    native = names(root, source, PREFIX)
    for path in native:
        write(package / path[len(PREFIX) :], raw(root, source, path))
    write(out / "source/pyproject.toml", raw(root, source, "packages/sql/aircx-pyproject.toml"))
    conditions = names(root, AUTHORITY, "spec/aircx/conditions")
    conditions = [path for path in conditions if path.endswith(".json")]
    if len(conditions) != 17:
        raise ValueError("Exact seventeen original condition definitions required")
    deltas = []
    for path in conditions:
        condition = json.loads(raw(root, AUTHORITY, path))["conditionId"]
        card_path = "rules/aircx/" + condition[6:] + "/card.yaml"
        before = raw(root, source, card_path)
        if phase == "production":
            from scripts.aircx_sql_custody import inventory

            row = inventory(root)[card_path]
            if sha(before) != row["proposed"]:
                raise ValueError("Production requires the exact admitted seventeen-card batch")
            after = before
        else:
            after = card(before, condition, phase)
        write(package / "cards" / (condition + ".json"), after)
        deltas.append({"path": card_path, "before": sha(before), "after": sha(after)})
    authorities = names(root, AUTHORITY, "spec/aircx")
    authorities += names(root, AUTHORITY, "packages/r/inst/aircx")
    authorities += names(root, AUTHORITY, "packages/sql/unitary_fcu/primitives")
    pins = []
    for path in authorities:
        body = raw(root, AUTHORITY, path)
        if path.startswith("spec/"):
            destination = package / "_data" / path
        elif path.startswith("packages/r/"):
            destination = package / "_data/calendar" / path[len("packages/r/inst/aircx/") :]
        else:
            destination = package / "_primitives" / Path(path).name
        write(destination, body)
        pins.append({"path": path, "sha256": sha(body), "bytes": len(body)})
    if phase == "production":
        from packages.sql.harness.aircx_artifact import POLICY, metadata_members, source_members
        from scripts.aircx_sql_custody import IDS

        if any(
            raw(root, source, row["path"]) != (root / row["path"]).read_bytes()
            for row in source_members(root)
        ):
            raise ValueError("Production worktree/source closure differs")
        if any(
            (root / row["path"]).read_bytes() != raw(root, AUTHORITY, row["path"]) for row in pins
        ):
            raise ValueError("Current authority differs from qualified source")
        metadata = metadata_members(root)
        if any(sha(raw(root, source, path)) != digest for path, digest in metadata.items()):
            raise ValueError("Production metadata/source closure differs")
        if (
            raw(root, source, "packages/sql/tools/prepare_aircx_artifact.py")
            != Path(__file__).read_bytes()
        ):
            raise ValueError("Production producer differs from selected commit")
        provenance = dict(
            production=True,
            privateFixture=False,
            phase="production",
            sourceCommit=source,
            authorityCommit=AUTHORITY,
            policyId=POLICY,
            ids=sorted(IDS),
            sourceMembers=source_members(root),
            metadataMembers=metadata,
            producerSha256=sha(raw(root, source, "packages/sql/tools/prepare_aircx_artifact.py")),
            authorityMembers=pins,
        )
        write(package / "source-provenance.json", encoded(provenance))
    lock = {
        p.relative_to(package).as_posix(): sha(p.read_bytes())
        for p in sorted(package.rglob("*"))
        if p.is_file()
    }
    write(package / "artifact_lock.json", encoded({"files": lock}))
    write(package / "_artifact.json", encoded({"sourceCommit": source, "phase": phase}))
    receipt = {
        "source": source,
        "authority": AUTHORITY,
        "phase": phase,
        "native": [{"path": p, "sha256": sha(raw(root, source, p))} for p in native],
        "authorityMembers": pins,
        "cards": deltas,
        "payload": lock,
        "candidateCalls": 0,
    }
    write(out / "receipt.json", encoded(receipt))
    return receipt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--phase", choices=("default", "positive", "production"), required=True)
    args = parser.parse_args()
    value = prepare(args.root, args.source, args.out, args.phase)
    print(value["source"], args.phase, len(value["native"]), "native members")


if __name__ == "__main__":
    main()
