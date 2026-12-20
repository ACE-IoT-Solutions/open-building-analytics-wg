"""Exact lexical R17 metadata projection; no scientific fixture changes."""

import hashlib
import json
from pathlib import Path

R_PATH = "packages/r/R/aircx-api.R"
PROPOSAL = "docs/evidence/aircx-r-native-20261216/_generated/combined-card-proposal-lexical"


def member_span(text, start, wanted):
    """Locate one object member value without rewriting other tokens."""
    decoder = json.JSONDecoder()
    assert text[start] == "{"
    offset = start + 1
    while True:
        while text[offset].isspace():
            offset += 1
        if text[offset] == "}":
            raise KeyError(wanted)
        key, offset = decoder.raw_decode(text, offset)
        while text[offset].isspace():
            offset += 1
        assert text[offset] == ":"
        offset += 1
        while text[offset].isspace():
            offset += 1
        begin = offset
        value, offset = decoder.raw_decode(text, offset)
        if key == wanted:
            return begin, offset, value
        while text[offset].isspace():
            offset += 1
        if text[offset] != ",":
            raise KeyError(wanted)
        offset += 1


def preceding_card_bytes(root: Path, path: Path):
    """Accept only frozen NIM or proposed R values, preserving outside bytes."""
    relative = path.relative_to(root).as_posix()
    base = root / PROPOSAL
    receipt = json.loads((base / "receipt.json").read_text())
    entries = {row["path"]: row for row in receipt["cards"]}
    if relative not in entries:
        return path.read_bytes()
    row = entries[relative]
    before = (base / "preimages" / relative).read_bytes()
    proposed = (base / "postimages" / relative).read_bytes()
    assert hashlib.sha256(before).hexdigest() == row["beforeSha256"]
    assert hashlib.sha256(proposed).hexdigest() == row["proposedSha256"]
    old_text, new_text = before.decode(), proposed.decode()
    old_impl, _, _ = member_span(old_text, 0, "implementations")
    new_impl, _, _ = member_span(new_text, 0, "implementations")
    old_start, old_end, old_r = member_span(old_text, old_impl, "r")
    new_start, new_end, new_r = member_span(new_text, new_impl, "r")
    assert old_text[:old_start] == new_text[:new_start]
    assert old_text[old_end:] == new_text[new_end:]
    expected = dict(old_r)
    expected.update(
        status="implemented",
        path=R_PATH,
        notes=(
            "Handwritten native R completed-window batch API with explicit commissioned "
            "aircx_binding and complete literal-authority comparisons; no canonical "
            "raw/confirmed projection."
        ),
    )
    assert new_r == expected
    from scripts.aircx_sql_custody import before_sql_bytes

    assert before_sql_bytes(root, relative, path.read_bytes()) in (before, proposed), relative
    return before
