"""Read fixed owned Source-observation metadata without SDK or evaluator imports."""

import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
from typing import Any

RULE = "openfdd.vav-2"
PROFILE = "openfdd-vav2-pandas-16b34032-v1"
AUTHORITY = "oba-vav2-observed15-original-16b34032-v1"
OUTPUT = "oba-vav2-source16-typed-indexed-v1"
SPEC = "spec/terminal-setback/v1/"
RULE_DIR = "rules/openfdd/vav-2/"
MEMBERSHIP = "spec/evaluation-profiles/_generated/terminal-setback-v1.json"
INDEX = SPEC + "_generated/observed15-AUTHORITY-INDEX.json"
INDEX_SHA = "31431b32025d71ae8a8bfc8d104fa81b2192ae46f862ac618cb28b6d760a94fb"


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def owned(root: Path, relative: str) -> Path:
    parts = PurePosixPath(relative)
    if parts.is_absolute() or not parts.parts or any(p in {".", ".."} for p in parts.parts):
        raise ValueError("Expected an owned relative resource path")
    anchor = root.resolve()
    path = anchor
    for part in parts.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError("Owned resource alias is not admitted: " + relative)
    if not stat.S_ISREG(path.stat().st_mode) or not path.resolve().is_relative_to(anchor):
        raise ValueError("Owned resource is not a regular file: " + relative)
    return path


def raw(root: Path, relative: str, expected: str | None = None) -> bytes:
    body = owned(root, relative).read_bytes()
    if expected is not None and sha(body) != expected:
        raise ValueError("Owned resource digest differs: " + relative)
    return body


def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in items:
        if key in result:
            raise ValueError("Duplicate metadata key")
        result[key] = value
    return result


def invalid_constant(value: str) -> Any:
    raise ValueError("Nonliteral JSON metadata constant: " + value)


def load(root: Path, relative: str, expected: str | None = None) -> Any:
    return json.loads(
        raw(root, relative, expected), object_pairs_hook=pairs, parse_constant=invalid_constant
    )


def records(root: Path) -> list[dict[str, Any]]:
    index = load(root, INDEX, INDEX_SHA)
    mapping = load(root, SPEC + "vector-map.json")
    if (
        index["caseCount"] != 15
        or mapping["minimumSourceVectors"] != 7
        or mapping["supplementalSourceVectors"] != 8
    ):
        raise ValueError("Wrong owned Source authority membership")
    if index["epochs"] != dict(
        retainedPrefixActualCalls=1,
        continuationActualCalls=14,
        single15Pass=False,
        prefixReplayed=False,
    ):
        raise ValueError("Wrong Source epoch provenance")
    rows = mapping["vectors"]
    if len(rows) != 15 or len({r["authorityId"] for r in rows}) != 15:
        raise ValueError("Partial/duplicate Source vector membership")
    result = []
    kinds = set()
    for observed, item in zip(index["cases"], rows):
        if (
            item["authorityId"] != observed["id"]
            or item["epoch"] != observed["epoch"]
            or item["kind"] != observed["kind"]
        ):
            raise ValueError("Source authority identity/order differs")
        minimum = observed["flags"]["applyQuality"] is True and observed["parameters"] == {}
        directory = (
            "vectors/" + item["kind"]
            if minimum
            else "supplemental-source-vectors/" + item["authorityId"]
        )
        prefix = RULE_DIR + directory
        if item["classification"] != (
            "minimum-source-profile" if minimum else "supplemental-source-profile"
        ):
            raise ValueError("Source cohort classification differs")
        for key, filename in [
            ("casePath", "case.json"),
            ("requestPath", "request.json"),
            ("expectedPath", "expected.json"),
        ]:
            if item[key] != prefix + "/" + filename:
                raise ValueError("Wrong exact owned vector destination")
        request_sha = observed["request"]["sha256"]
        expected_sha = observed["expectedSourceObserved"]["sha256"]
        if item["requestSHA256"] != request_sha or item["expectedSHA256"] != expected_sha:
            raise ValueError("Source expected/request authority differs")
        request = load(root, item["requestPath"], request_sha)
        expected = load(root, item["expectedPath"], expected_sha)
        case = load(root, item["casePath"])
        kind = "boundary" if item["kind"] == "override" else item["kind"]
        if (
            case["params"] != {}
            or type(case["tolerance"].get("absoluteSeconds")) is not int
            or case["tolerance"] != {"absoluteSeconds": 0}
            or case["basis"]["kind"] != "oracle"
        ):
            raise ValueError("Wrong read-only Source case metadata")
        if case["id"] != "vav2-" + observed["id"] or case["kind"] != kind:
            raise ValueError("Owned case identity differs")
        if (
            request["context"] != observed["flags"]
            or request["sourceParameters"] != observed["parameters"]
            or len(expected["source16"]) != 16
        ):
            raise ValueError("Source observable contract differs")
        if minimum:
            kinds.add(kind)
        files = {
            "case": dict(path=item["casePath"], sha256=sha(raw(root, item["casePath"]))),
            "request": dict(path=item["requestPath"], sha256=request_sha),
            "expected": dict(path=item["expectedPath"], sha256=expected_sha),
        }
        result.append(
            dict(
                id=case["id"],
                authorityId=observed["id"],
                title=case["title"],
                kind=kind,
                minimum=minimum,
                epoch=item["epoch"],
                files=files,
            )
        )
    if (
        kinds != {"healthy", "fault", "boundary", "missing", "gap", "gate_off", "irregular"}
        or sum(r["minimum"] for r in result) != 7
    ):
        raise ValueError("Missing seven minimum Source kinds")
    actual = {
        p.relative_to(root.resolve()).as_posix()
        for category in ("vectors", "supplemental-source-vectors")
        for p in (root.resolve() / RULE_DIR / category).glob("*/*")
        if p.is_file() or p.is_symlink()
    }
    if actual != {ref["path"] for row in result for ref in row["files"].values()}:
        raise ValueError("Extra/missing owned vector file")
    return result
