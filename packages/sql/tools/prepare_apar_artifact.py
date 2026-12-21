"""Prepare committed APAR source/card contexts, without importing any candidate."""

import argparse
import hashlib
import json
import runpy
import subprocess
from pathlib import Path

PACKAGE = "packages/sql/apar"
EVIDENCE = "docs/evidence/apar-sql-native-20261217/_generated"
ORIGINAL = "02ee04a829251b0f68364741b745d5cde1c9df53"
AUTHORITY_SHA = "45a5af95159bb3dda30a5c15cb5269c2aafd2863116a00a36b80af384e0fc7f3"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(root, ref, path):
    return subprocess.check_output(["git", "show", f"{ref}:{path}"], cwd=root)


def files(root, ref, prefix):
    return subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", ref, "--", prefix], cwd=root, text=True
    ).splitlines()


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(data)


def encoded(value):
    return json.dumps(value, indent=2, ensure_ascii=True, allow_nan=False).encode() + b"\n"


def capability_span(raw):
    """Own JSON member locations, preserving every byte outside implementations.sql."""
    decoder = json.JSONDecoder()
    text = raw.decode("utf-8")

    def member(start, wanted):
        position = start + 1
        while True:
            while text[position].isspace() or text[position] == ",":
                position += 1
            if text[position] == "}":
                raise ValueError("Missing source metadata member")
            key, position = decoder.raw_decode(text, position)
            while text[position].isspace():
                position += 1
            if text[position] != ":":
                raise ValueError("Malformed source object")
            position += 1
            while text[position].isspace():
                position += 1
            _, end = decoder.raw_decode(text, position)
            if key == wanted:
                return position, end
            position = end

    root = next(index for index, char in enumerate(text) if not char.isspace())
    start, _ = member(root, "implementations")
    left, right = member(start, "sql")
    return text, left, right


def card_fixture(raw, number, positive):
    card = json.loads(raw)
    if card["id"] != f"apar.r{number:02}" or card["family"] != "apar":
        raise ValueError("Original APAR identity differs")
    capability = card["implementations"]["sql"]
    if capability["status"] != "not_implemented" or capability["path"] is not None:
        raise ValueError("Require original unavailable APAR source")
    if not positive:
        return raw
    text, left, right = capability_span(raw)
    replacement = dict(capability, status="implemented", path=f"{PACKAGE}/rules/r{number:02}.sql")
    result = (text[:left] + json.dumps(replacement, separators=(",", ":")) + text[right:]).encode()
    before, after = json.loads(raw), json.loads(result)
    after["implementations"]["sql"] = before["implementations"]["sql"]
    if before != after:
        raise ValueError("Private card fixture changed outside SQL capability")
    return result


def production_guard(root, ref):
    """Load metadata-only code after its complete physical/Git closure agrees."""
    helper = "scripts/apar_sql_custody.py"
    prefix = "docs/evidence/apar-sql-native-20261217/_generated/integration-proposal"
    index = prefix + "/cards-proposal.json"
    document = json.loads(blob(root, ref, index))
    rows = document["cards"]
    expected = {f"rules/apar/r{n:02}/card.yaml" for n in range(1, 29)}
    if len(rows) != 28 or {row["path"] for row in rows} != expected:
        raise ValueError("Production APAR SQL requires exactly28 frozen card pairs")
    paths = [helper, index] + [
        prefix + "/" + lane + "/" + relative
        for relative in sorted(expected)
        for lane in ("card-preimages", "card-proposed")
    ]
    pins = {}
    for name in paths:
        raw = blob(root, ref, name)
        if (root / name).is_symlink() or (root / name).read_bytes() != raw:
            raise ValueError("Production APAR custody differs from committed source: " + name)
        pins[name] = sha(raw)
    guard = runpy.run_path(str(root / helper))
    guard["inventory"](root)
    for row in rows:
        raw = blob(root, ref, row["path"])
        if (root / row["path"]).read_bytes() != raw or sha(raw) != row["proposed"]:
            raise ValueError("Production APAR SQL requires the complete committed admission")
    return guard, pins


def produce(root, ref, destination, positive, production=False):
    if destination.exists():
        raise FileExistsError("Refuse existing artifact context")
    ref = subprocess.check_output(
        ["git", "rev-parse", ref + "^{commit}"], cwd=root, text=True
    ).strip()
    if positive and production:
        raise ValueError("Private-positive and production phases are distinct")
    guard, production_pins = production_guard(root, ref) if production else (None, {})
    authority_bytes = blob(root, ref, EVIDENCE + "/authority-before.json")
    if sha(authority_bytes) != AUTHORITY_SHA:
        raise ValueError("Frozen APAR authority ledger differs")
    authority = json.loads(authority_bytes)
    if authority["sourceCommit"] != ORIGINAL:
        raise ValueError("Original APAR source identity differs")
    original_pins = {record["path"]: record for record in authority["files"]}
    for name, pin in original_pins.items():
        # Production carries the complete frozen authority in its committed source.
        # Only the 28 admitted cards need the existing exact capability inverse.
        # Verify every original byte pin without requiring an unpublished ancestor.
        raw = blob(root, ref if production else ORIGINAL, name)
        if guard is not None and name in {
            f"rules/apar/r{number:02}/card.yaml" for number in range(1, 29)
        }:
            raw = guard["before_sql_bytes"](root, name, raw)
        if sha(raw) != pin["sha256"] or len(raw) != pin["bytes"]:
            raise ValueError("Original APAR authority differs: " + name)
    package = destination / "apar"
    source = dict(production_pins)
    for name in files(root, ref, PACKAGE):
        relative = Path(name).relative_to(PACKAGE)
        if any(part in {"cards", "_primitives", "__pycache__"} for part in relative.parts):
            raise ValueError("Committed source contains generated artifact state")
        if relative.as_posix() in {"_artifact.json", "artifact_lock.json"}:
            raise ValueError("Committed source contains a generated root lock")
        raw = blob(root, ref, name)
        write(package / relative, raw)
        source[name] = sha(raw)
    for name in files(root, ref, "packages/sql/unitary_fcu/primitives"):
        raw = blob(root, ref, name)
        # Exact native-source dependency: this producer does not generate arithmetic.
        write(package / "_primitives" / Path(name).name, raw)
        source[name] = sha(raw)
    deltas = []
    for number in range(1, 29):
        name = f"rules/apar/r{number:02}/card.yaml"
        raw = blob(root, ref, name)
        before = guard["before_sql_bytes"](root, name, raw) if guard is not None else raw
        if sha(before) != original_pins[name]["sha256"]:
            raise ValueError("Canonical APAR card differs from frozen authority")
        post = raw if production else card_fixture(raw, number, positive)
        write(package / "cards" / f"r{number:02}.json", post)
        source[name] = sha(raw)
        deltas.append(dict(path=name, before=sha(before), after=sha(post)))
    for source_name, target in (
        ("spec/apar/registry.json", "registry.json"),
        ("spec/apar-binding.schema.json", "binding.schema.json"),
    ):
        raw = blob(root, ref, source_name)
        if sha(raw) != original_pins[source_name]["sha256"]:
            raise ValueError("Original APAR metadata differs")
        write(package / target, raw)
        source[source_name] = sha(raw)
    write(package / "original-authority.json", authority_bytes)
    for name, target in (
        ("packages/sql/apar-pyproject.toml", "pyproject.toml"),
        (
            "packages/sql/tools/prepare_apar_artifact.py",
            "tools/prepare_apar_artifact.py",
        ),
    ):
        raw = blob(root, ref, name)
        write(destination / target, raw)
        source[name] = sha(raw)
    write(
        package / "source-provenance.json",
        encoded(
            dict(
                sourceCommit=ref,
                originalAuthority=ORIGINAL,
                sourceFiles=source,
                privatePositive=positive,
                production=production,
                capabilityDeltas=deltas,
            )
        ),
    )
    members = {
        path.relative_to(package).as_posix(): sha(path.read_bytes())
        for path in sorted(package.rglob("*"))
        if path.is_file()
    }
    manifest = encoded(dict(files=members))
    write(package / "_artifact.json", manifest)
    write(package / "artifact_lock.json", encoded(dict(manifestSha256=sha(manifest))))
    receipt = dict(
        sourceCommit=ref,
        privatePositive=positive,
        production=production,
        members=len(members),
        manifestSha256=sha(manifest),
        sourceFiles=source,
        capabilityDeltas=deltas,
    )
    write(destination / "producer-receipt.json", encoded(receipt))
    print(
        json.dumps(
            {
                key: receipt[key]
                for key in (
                    "sourceCommit",
                    "privatePositive",
                    "members",
                    "manifestSha256",
                )
            }
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--ref", required=True)
    parser.add_argument("--out", type=Path, required=True)
    phase = parser.add_mutually_exclusive_group()
    phase.add_argument("--private-positive", action="store_true")
    phase.add_argument("--production", action="store_true")
    args = parser.parse_args()
    produce(args.repo, args.ref, args.out, args.private_positive, args.production)
