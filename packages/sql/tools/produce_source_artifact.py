"""Committed-data-only twelve-rule manufacturer; no evaluator, parser or driver imports."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess

IDS = tuple(
    "openfdd." + slug
    for slug in (
        "sched-1",
        "sched-247",
        "sched-motor-offhrs",
        "short-cycle",
        "reset-1",
        "trim-1",
        *("econ-" + str(i) for i in range(1, 7)),
    )
)
PHASES = ("default", "private-positive", "production")
NOTES = "Native retrospective SQL with source-profile semantics; production conformance evidence is reported separately."


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return json.dumps(value, ensure_ascii=True, allow_nan=False, indent=2).encode() + b"\n"


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)


def safe(name):
    if type(name) is not str:
        raise ValueError("Projection member is not text")
    path = PurePosixPath(name)
    if not name or path.is_absolute() or str(path) != name or ".." in path.parts:
        raise ValueError("Unsafe projection member")
    return name


def raw(root, commit, name):
    safe(name)
    mode = subprocess.check_output(
        ["git", "ls-tree", commit, "--", name], cwd=root, text=True
    ).split()
    if not mode or mode[0] not in ("100644", "100755"):
        raise ValueError("Source is absent or is not a regular Git member: " + name)
    return subprocess.check_output(["git", "show", commit + ":" + name], cwd=root)


def sql_span(text):
    decoder = json.JSONDecoder()

    def skip(index):
        while index < len(text) and text[index] in " \r\n\t":
            index += 1
        return index

    def member(index, wanted):
        if text[index] != "{":
            raise ValueError("Card parent is not an object")
        index = skip(index + 1)
        while text[index] != "}":
            key, index = decoder.raw_decode(text, index)
            index = skip(index)
            if text[index] != ":":
                raise ValueError("Card separator is malformed")
            start = skip(index + 1)
            _, end = decoder.raw_decode(text, start)
            if key == wanted:
                return start, end
            index = skip(end)
            if text[index] != ",":
                break
            index = skip(index + 1)
        raise ValueError("Missing card member")

    left, _ = member(skip(0), "implementations")
    return member(left, "sql")


def card_image(content, selected, path, phase, approved):
    value = json.loads(content)
    if value.get("id") != selected or value.get("family") != "openfdd":
        raise ValueError("Wrong canonical card identity")
    sql = value["implementations"]["sql"]
    if phase == "production":
        if (
            sql.get("status") != "implemented"
            or sql.get("path") != path
            or sql.get("expressible") is not True
            or sql.get("reason") is not None
            or sql.get("notes") != NOTES
        ):
            raise ValueError("Production requires actual canonical SQL admission")
        return content
    if sql.get("status") != "not_implemented" or sql.get("path") is not None:
        raise ValueError("Default/private requires canonical NIM preimage")
    if phase == "default":
        return content
    text = content.decode("utf-8")
    left, right = sql_span(text)
    post = approved
    post_text = post.decode("utf-8")
    post_left, post_right = sql_span(post_text)
    proposed = json.loads(post)["implementations"]["sql"]
    if proposed != dict(sql, status="implemented", path=path, notes=NOTES):
        raise ValueError("Private capability differs from approved SQL-only delta")
    if (
        text[:left].encode() != post_text[:post_left].encode()
        or text[right:].encode() != post_text[post_right:].encode()
    ):
        raise ValueError("Private card changed raw bytes outside SQL value")
    reverted = json.loads(post)
    reverted["implementations"]["sql"] = sql
    if reverted != value:
        raise ValueError("Private card changed outside its SQL capability")
    return post


def seal(base, phase=None):
    members = {
        path.relative_to(base).as_posix(): sha(path.read_bytes())
        for path in sorted(base.rglob("*"))
        if path.is_file()
    }
    value = {"files": members}
    if phase is not None:
        value["phase"] = phase
    manifest = encoded(value)
    write(base / "_artifact.json", manifest)
    write(base / "artifact_lock.json", encoded({"manifestSha256": sha(manifest)}))
    return sha(manifest)


def produce(root, source, projection_path, projection_sha, phase, out):
    if out.exists():
        raise FileExistsError("Refuse existing artifact context")
    projection_raw = projection_path.read_bytes()
    if sha(projection_raw) != projection_sha:
        raise ValueError("Reviewed projection bytes differ")
    projection = json.loads(projection_raw)
    required = {
        "version",
        "sourceCommit",
        "sourceFiles",
        "payload",
        "cards",
        "resources",
        "controls",
        "authority",
    }
    if type(projection) is not dict or set(projection) != required or projection["version"] != 1:
        raise ValueError("Projection contract differs")
    commit = subprocess.check_output(
        ["git", "rev-parse", source + "^{commit}"], cwd=root, text=True
    ).strip()
    if projection["sourceCommit"] != commit or phase not in PHASES:
        raise ValueError("Committed source/phase differs")
    if set(projection["cards"]) != set(IDS):
        raise ValueError("Projection must contain exactly twelve cards")
    cache = {}
    for name, expected in projection["sourceFiles"].items():
        content = raw(root, commit, name)
        if sha(content) != expected:
            raise ValueError("Committed source pin differs: " + name)
        cache[name] = content
    for name, expected in projection["authority"].items():
        if sha(raw(root, commit, name)) != expected:
            raise ValueError("Independent original authority differs: " + name)
    mapped = list(projection["payload"].values()) + list(projection["resources"].values())
    mapped += list(projection["controls"].values())
    mapped += [
        entry[key]
        for entry in projection["cards"].values()
        for key in ("source", "before", "proposed")
    ]
    if set(mapped) != set(cache):
        raise ValueError("Projection source membership is not closed")
    package = out / "src/oba_source_sql"
    destinations = set()
    reserved = {
        "_artifact.json",
        "artifact_lock.json",
        "_card_pins.json",
        "source-provenance.json",
        "source-projection.json",
    }
    for lane in ("payload", "resources"):
        for target, origin in projection[lane].items():
            safe(target)
            if target in destinations or target in reserved or target.startswith("cards/"):
                raise ValueError("Duplicate/generated payload target")
            if target in {"schedule_runtime/_artifact.json", "schedule_runtime/artifact_lock.json"}:
                raise ValueError("Nested manifest must be generated last")
            destinations.add(target)
            write(package / target, cache[origin])
    card_pins = {}
    for selected, entry in projection["cards"].items():
        if set(entry) != {"source", "path", "images", "before", "proposed"} or set(
            entry["images"]
        ) != set(PHASES):
            raise ValueError("Card projection contract differs")
        slug = selected.removeprefix("openfdd.")
        family = (
            "schedule_runtime"
            if selected in IDS[:4]
            else "reset_trim"
            if selected in IDS[4:6]
            else "economizer"
        )
        if (
            entry["source"] != "rules/openfdd/" + slug + "/card.yaml"
            or entry["path"] != "packages/sql/" + family + "/rules/" + slug + ".sql"
        ):
            raise ValueError("Card path pairing differs")
        if (
            sha(cache[entry["before"]]) != entry["images"]["default"]
            or sha(cache[entry["proposed"]]) != entry["images"]["production"]
        ):
            raise ValueError("Approved before/post card witnesses differ")
        content = card_image(
            cache[entry["source"]], selected, entry["path"], phase, cache[entry["proposed"]]
        )
        if sha(content) != entry["images"][phase]:
            raise ValueError("Reviewed phase-specific card image differs")
        card_pins[selected] = sha(content)
        write(package / "cards" / (selected + ".json"), content)
        if selected in IDS[:4]:
            write(package / "schedule_runtime/cards" / (slug + ".json"), content)
    write(package / "_card_pins.json", encoded(card_pins))
    write(package / "source-projection.json", projection_raw)
    write(
        package / "source-provenance.json",
        encoded(
            {
                "sourceCommit": commit,
                "projectionSha256": projection_sha,
                "phase": phase,
                "privateFixture": phase == "private-positive",
                "production": phase == "production",
                "sourceFiles": projection["sourceFiles"],
                "authority": projection["authority"],
            }
        ),
    )
    nested_sha = seal(package / "schedule_runtime")
    manifest_sha = seal(package, phase)
    for target, origin in projection["controls"].items():
        safe(target)
        write(out / target, cache[origin])
    receipt = {
        "sourceCommit": commit,
        "projectionSha256": projection_sha,
        "phase": phase,
        "manifestSha256": manifest_sha,
        "scheduleManifestSha256": nested_sha,
        "cardPins": card_pins,
        "candidateImports": 0,
        "databaseCalls": 0,
    }
    write(out / "PREPARATION.json", encoded(receipt))
    return receipt


def main():
    parser = argparse.ArgumentParser()
    for name in ("root", "projection", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--projection-sha256", required=True)
    parser.add_argument("--phase", choices=PHASES, required=True)
    args = parser.parse_args()
    print(
        json.dumps(
            produce(
                args.root,
                args.source,
                args.projection,
                args.projection_sha256,
                args.phase,
                args.out,
            )
        )
    )


if __name__ == "__main__":
    main()
