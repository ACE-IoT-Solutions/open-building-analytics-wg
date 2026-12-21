"""Preserve pinned OCL metadata and the exact full-Brick attribution successor."""

import hashlib
import json
from pathlib import Path

from scripts.r12_card_custody import safe_file

EVIDENCE = Path("docs/evidence/ocl-historical-custody-20261218/_generated")
INDEX_SHA = "fa913a22b504ecc790c4949e1d55cb99cbeb057e4435d42b48b5168bcef11d87"
MEMBERS = {"docs/THIRD_PARTY_NOTICES.md", "licenses/manifest.json", "rules/crosswalk.yaml"}


def sha(body):
    return hashlib.sha256(body).hexdigest()


BRICK_NOTICE_BEFORE = "204e67c6335bc60e888151d0800a00535ab110eeaee600666a0a4faebc5bdd77"
BRICK_NOTICE_AFTER = "bd816834407a60d797d264624f6172f06a6c8f7f0ad9b70429889d8f398bd112"
BRICK_NOTICE_EDITS = [
    (
        (
            b"The lock at spec/ontologies/lock.json records upstream versions, sou"
            b"rce hashes and local asset\nhashes. Brick 1.5.0 is the complete, unch"
            b"anged release asset, replacing the earlier term slice. QUDT and Hays"
            b"tack remain reduced witnesses. Selection is an OBA modification:\nQUD"
            b"T retains only selected subject type/label triples; Haystack retains"
            b" only\ncomplete definition blocks for required markers. The lock iden"
            b"tifies each selection and its scope.\n"
        ),
        (
            b"The lock at spec/ontologies/lock.json records exact upstream version"
            b"s, source-file hashes and local\nsubset hashes. Local files are reduc"
            b"ed term witnesses, not complete ontologies. Selection is an OBA\nmodi"
            b"fication: Brick and QUDT retain only selected subject type/label tri"
            b"ples; Haystack retains only\ncomplete definition blocks for required "
            b"markers. The lock identifies each selection and its scope.\n"
        ),
    ),
    (
        (
            b"| Complete Brick 1.5.0 release asset | Copyright (c) 2016\xe2\x80\x932026 Bri"
            b"ck Consortium, Inc.; BSD-3-Clause; unmodified | licenses/Brick-1.5.0"
            b"-BSD-3-Clause.txt |"
        ),
        (
            b"| Brick 1.5.0 term slice | Copyright (c) 2016\xe2\x80\x932026 Brick Consortiu"
            b"m, Inc.; BSD-3-Clause | licenses/Brick-1.5.0-BSD-3-Clause.txt |"
        ),
    ),
]


def before_brick_notice(body):
    """Invert only the exact full-Brick attribution successor, preserving every other byte."""
    if sha(body) != BRICK_NOTICE_AFTER:
        return body
    for current, previous in BRICK_NOTICE_EDITS:
        body = body.replace(current, previous, 1)
    if sha(body) != BRICK_NOTICE_BEFORE:
        raise ValueError("Brick notice inverse differs from the owned previous bytes")
    return body


def inventory(root):
    raw = safe_file(root, EVIDENCE / "proposal.json")
    if sha(raw) != INDEX_SHA:
        raise ValueError("OCL historical custody index differs")
    rows = json.loads(raw)["files"]
    if len(rows) != 3 or {row["path"] for row in rows} != MEMBERS:
        raise ValueError("OCL historical custody membership differs")
    for row in rows:
        for lane in ("before", "after"):
            if sha(safe_file(root, EVIDENCE / lane / row["path"])) != row[lane]:
                raise ValueError("OCL historical metadata witness differs")
    return {row["path"]: row for row in rows}


def preserves_metadata(root, relative, original_sha):
    """No new original hashes, content mutations or aliases receive an exception."""
    if relative not in MEMBERS:
        return False
    try:
        row = inventory(root)[relative]
        body = safe_file(root, relative)
        if relative == "docs/THIRD_PARTY_NOTICES.md":
            body = before_brick_notice(body)
        return original_sha == row["before"] and sha(body) == row["after"]
    except (OSError, ValueError, TypeError, KeyError):
        return False


def custody_paths(root):
    inventory(root)
    return [
        Path(root) / "scripts/ocl_metadata_custody.py",
        Path(root) / EVIDENCE / "proposal.json",
    ] + [
        Path(root) / EVIDENCE / lane / relative
        for relative in sorted(MEMBERS)
        for lane in ("before", "after")
    ]
