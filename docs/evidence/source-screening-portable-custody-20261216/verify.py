"""Verify original evidence without extracting or executing archive members."""

import hashlib
import json
from pathlib import Path
import tarfile

BASE = Path(__file__).resolve().parent / "_generated"
CHECKPOINT_SHA = "155fc32c66637a625668bb60d652813a1a2b1312240c9ddc2eb4f61ba12099db"
COMMIT = "16b34032255f76fc4ff527c094c1b63f6f7085bd"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(body):
    return hashlib.sha256(body).hexdigest()


def verify(base=BASE):
    index = json.loads((base / "archive-index.json").read_bytes())
    require(index["checkpointSha256"] == CHECKPOINT_SHA, "Index checkpoint identity differs")
    require(index["sourceCommit"] == COMMIT, "Index source identity differs")
    archive_path = base / "original-checkpoint.tar.gz"
    require(digest(archive_path.read_bytes()) == index["archiveSha256"], "Archive digest differs")
    bodies = {}
    with tarfile.open(archive_path, "r:gz") as archive:
        for member in archive:
            require(member.isfile(), "Non-file archive member")
            require(member.name not in bodies, "Duplicate archive member")
            stream = archive.extractfile(member)
            if stream is None:
                raise ValueError("Unreadable archive member")
            bodies[member.name] = stream.read()
    rows = index["files"]
    require(len(rows) == len({r["path"] for r in rows}), "Duplicate index member")
    require(set(bodies) == {r["path"] for r in rows}, "Archive/index membership differs")
    for record in rows:
        body = bodies[record["path"]]
        require(len(body) == record["bytes"], "Member size differs: " + record["path"])
        require(digest(body) == record["sha256"], "Member digest differs: " + record["path"])
    checkpoint = bodies["checkpoint.json"]
    require(digest(checkpoint) == CHECKPOINT_SHA, "Original checkpoint differs")
    manifest = json.loads(checkpoint)
    require(manifest["sourceCommit"] == COMMIT, "Checkpoint source identity differs")
    expected, original_count = {"checkpoint.json"}, 0
    for part in manifest["parts"]:
        body = bodies[part["path"]]
        require(digest(body) == part["sha256"], "Original manifest part differs")
        expected.add(part["path"])
        records = json.loads(body)["files"]
        require(len(records) == part["files"], "Original manifest count differs")
        for record in records:
            body = bodies[record["path"]]
            require(len(body) == record["bytes"], "Original evidence size differs")
            require(digest(body) == record["sha256"], "Original evidence digest differs")
            require(record["path"] not in expected, "Duplicate original evidence")
            expected.add(record["path"])
            original_count += 1
    source_path = "upstream/original-source-manifest.json"
    expected.add(source_path)
    original_source = (
        "docs/evidence/openfdd-ahu-six-pre-native/_generated/original-source-manifest.json"
    )
    require(
        bodies[source_path] == bodies[original_source], "Source manifest is not checkpoint-bound"
    )
    source = json.loads(bodies[source_path])
    require(source["commit"] == COMMIT, "Upstream source identity differs")
    for record in source["files"]:
        name = "upstream/" + record["path"]
        body = bodies[name]
        require(len(body) == record["bytes"], "Upstream source size differs")
        require(digest(body) == record["sha256"], "Upstream source digest differs")
        require(name not in expected, "Duplicate upstream source")
        expected.add(name)
    require(original_count == 988, "Original evidence count differs")
    require(len(source["files"]) == 51, "Upstream source count differs")
    require(set(bodies) == expected, "Unbound archive member")
    return dict(originalEvidence=original_count, upstreamSources=51, archiveMembers=len(bodies))


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True))
