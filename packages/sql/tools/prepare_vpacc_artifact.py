"""Produce exclusive committed default/private VPACC source artifacts; no evaluation."""

import argparse
import hashlib
import json
import runpy
import subprocess
from pathlib import Path

AUTHORITY = "923b51815bb84fdac71b290e789ca6ad213a9b4e"
PRIMITIVES = "8dd295d5d9f4fd533820be28bebe149ce6a5123c"
# Published immutable snapshot carrying the same six qualified primitive files.
PRIMITIVE_WITNESS = "cf7b67e80938a7cc7fde54a1bb944213ca13bf97"
NAMES = ("airflow", "zone-temperature", "reheat-differential")
POLICY = "oba-vpacc-6964-corrected-60s-v1"
PREFIX = "packages/sql/vpacc/"


def raw(root, source, path):
    return subprocess.check_output(["git", "show", source + ":" + path], cwd=root)


def paths(root, source, prefix):
    return subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", source, "--", prefix], cwd=root, text=True
    ).splitlines()


def sha(value):
    return hashlib.sha256(value).hexdigest()


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(content)


def document(value):
    return json.dumps(value, indent=2, ensure_ascii=True, allow_nan=False).encode() + b"\n"


def member(text, key):
    decoder = json.JSONDecoder()
    i = 0
    while text[i].isspace():
        i += 1
    if text[i] != "{":
        raise ValueError("Object required")
    i += 1
    while True:
        while text[i].isspace() or text[i] == ",":
            i += 1
        if text[i] == "}":
            raise ValueError("Missing owned object member: " + key)
        name, i = decoder.raw_decode(text, i)
        while text[i].isspace():
            i += 1
        if text[i] != ":":
            raise ValueError("Object separator")
        i += 1
        while text[i].isspace():
            i += 1
        start = i
        value, i = decoder.raw_decode(text, i)
        if name == key:
            return start, i, value


def card(raw_card, name, phase):
    text = raw_card.decode("utf-8")
    start, end, _ = member(text, "implementations")
    sql_start, sql_end, original = member(text[start:end], "sql")
    if original["status"] != "not_implemented" or original["path"] is not None:
        raise ValueError("Original SQL capability must remain unavailable")
    if phase == "default":
        return raw_card
    proposed = dict(original, status="implemented", path=PREFIX + "rules/" + name + ".sql")
    replacement = json.dumps(proposed, ensure_ascii=True, separators=(",", ":"))
    left, right = start + sql_start, start + sql_end
    result = (text[:left] + replacement + text[right:]).encode("utf-8")
    # Outside the exact SQL value, not merely a decoded projection, remains byte exact.
    assert result[: len(text[:left].encode())] == text[:left].encode()
    assert result.endswith(text[right:].encode())
    before, after = json.loads(raw_card), json.loads(result)
    after["implementations"]["sql"] = before["implementations"]["sql"]
    assert after == before
    return result


def prepare(root, source, out, phase):
    source = subprocess.check_output(
        ["git", "rev-parse", source + "^{commit}"], cwd=root, text=True
    ).strip()
    if out.exists():
        raise FileExistsError(out)
    metadata_members = []
    guard = None
    if phase == "production":
        helper = "scripts/vpacc_sql_custody.py"
        prefix = "docs/evidence/vpacc-sql-production-source-20261217/_generated/"
        index = prefix + "cards-proposal.json"
        record = json.loads(raw(root, source, index))
        if len(record["cards"]) != 3 or {r["id"] for r in record["cards"]} != {
            "vpacc." + n for n in NAMES
        }:
            raise ValueError("Production VPACC requires exact three-card custody")
        names = [helper, index] + [
            prefix + lane + "/rules/vpacc/" + n + "/card.yaml"
            for n in NAMES
            for lane in ("card-before", "card-proposed")
        ]
        for path in names:
            content = raw(root, source, path)
            if (root / path).is_symlink() or (root / path).read_bytes() != content:
                raise ValueError("Physical VPACC custody differs from committed source")
            metadata_members.append(dict(path=path, bytes=len(content), sha256=sha(content)))
        guard = runpy.run_path(str(root / helper))
        guard["inventory"](root)
        for r in record["cards"]:
            content = raw(root, source, r["path"])
            if (root / r["path"]).read_bytes() != content or sha(content) != r["proposed"]:
                raise ValueError("Production VPACC requires all three committed postimages")
    out.mkdir(parents=True)
    package = out / "vpacc"
    source_members = []
    for path in paths(root, source, PREFIX):
        content = raw(root, source, path)
        write(package / path.removeprefix(PREFIX), content)
        source_members.append(dict(path=path, bytes=len(content), sha256=sha(content)))
    canonical_registry = raw(root, AUTHORITY, "spec/vpacc/registry.json")
    if (package / "registry.json").read_bytes() != canonical_registry:
        raise ValueError("Registry differs from independently frozen authority")
    if (
        phase == "production"
        and raw(root, source, "spec/vpacc/registry.json") != canonical_registry
    ):
        raise ValueError("Current VPACC registry differs from qualified authority")
    primitive_files = []
    witness = PRIMITIVE_WITNESS if phase == "production" else PRIMITIVES
    for name in (
        "duckdb.sql",
        "postgres-parts.sql",
        "postgres-underflow.sql",
        "postgres-overflow.sql",
        "postgres-operations.sql",
        "README.md",
    ):
        path = "packages/sql/unitary_fcu/primitives/" + name
        content = raw(root, witness, path)
        if phase == "production" and raw(root, source, path) != content:
            raise ValueError("Current primitive source differs from qualified primitive bytes")
        write(package / "_primitives" / name, content)
        primitive_files.append(
            dict(path=path, sourceCommit=PRIMITIVES, bytes=len(content), sha256=sha(content))
        )
    authority_members = []
    for name in NAMES:
        path = "rules/vpacc/" + name + "/card.yaml"
        content = raw(root, AUTHORITY, path)
        if guard is not None:
            current = raw(root, source, path)
            if guard["before_sql_bytes"](root, path, current) != content:
                raise ValueError("Production card inverse differs from original authority")
            produced = current
        else:
            produced = card(content, name, phase)
        write(package / "cards" / (name + ".json"), produced)
        authority_members.append(dict(path=path, bytes=len(content), sha256=sha(content)))
    pyproject = raw(root, source, "packages/sql/vpacc-pyproject.toml")
    write(out / "pyproject.toml", pyproject)
    source_members.append(
        dict(path="packages/sql/vpacc-pyproject.toml", bytes=len(pyproject), sha256=sha(pyproject))
    )
    write(
        package / "source-provenance.json",
        document(
            dict(
                sourceCommit=source,
                authorityCommit=AUTHORITY,
                primitiveWitnessCommit=witness,
                policyId=POLICY,
                ids=sorted("vpacc." + name for name in NAMES),
                sourceMembers=source_members,
                primitiveMembers=primitive_files,
                cardPreimages=authority_members,
                metadataMembers=metadata_members,
                producerSha256=sha(
                    raw(root, source, "packages/sql/tools/prepare_vpacc_artifact.py")
                ),
                phase=phase,
                privateFixture=phase == "positive",
                production=phase == "production",
            )
        ),
    )
    write(package / "_artifact.json", document(dict(sourceCommit=source, phase=phase)))
    files = {}
    for path in sorted(package.rglob("*")):
        if path.is_file() and path != package / "_artifact.json":
            files[path.relative_to(package).as_posix()] = sha(path.read_bytes())
    write(package / "artifact_lock.json", document(dict(files=files)))
    write(
        out / "PREPARATION.json",
        document(
            dict(
                sourceCommit=source,
                authorityCommit=AUTHORITY,
                phase=phase,
                primitiveWitnessCommit=witness,
                payloadFiles=len(files) + 2,
                sourceMembers=source_members,
                primitiveMembers=primitive_files,
                cardPreimages=authority_members,
                candidateInvocations=0,
            )
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--source", required=True)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--phase", required=True, choices=("default", "positive", "production"))
    args = parser.parse_args()
    prepare(args.root, args.source, args.out, args.phase)
