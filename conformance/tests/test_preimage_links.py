"""Archived notes keep their bytes while links retain their canonical source meaning."""

import hashlib
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.check_links import ORIGINS, check_links  # noqa: E402


@pytest.fixture
def archived_notes(tmp_path):
    current = tmp_path / "rules/example/notes.md"
    current.parent.mkdir(parents=True)
    current.write_text("[API](API.md)\n")
    current.with_name("API.md").write_text("API\n")
    archived = tmp_path / "docs/evidence/preimage/notes.md"
    archived.parent.mkdir(parents=True)
    archived.write_bytes(current.read_bytes())
    record = {
        "path": str(archived.relative_to(tmp_path)),
        "origin": str(current.relative_to(tmp_path)),
        "sha256": hashlib.sha256(archived.read_bytes()).hexdigest(),
    }
    (tmp_path / ORIGINS).write_text(json.dumps({"formatVersion": 1, "files": [record]}))
    return tmp_path, current, archived, record


def test_original_relative_link_is_checked_without_rewriting_the_archive(archived_notes):
    root, _, archived, _ = archived_notes
    original = archived.read_bytes()
    assert check_links(root) == []
    assert archived.read_bytes() == original


def test_missing_original_target_still_fails_for_the_archive(archived_notes):
    root, current, archived, _ = archived_notes
    current.with_name("API.md").unlink()
    failures = check_links(root)
    assert len(failures) == 2
    assert any(str(archived.relative_to(root)) in item for item in failures)


def test_changed_preimage_is_rejected_before_origin_resolution(archived_notes):
    root, _, archived, _ = archived_notes
    archived.write_text("[Unknown](missing.md)\n")
    with pytest.raises(ValueError, match="Changed pinned Markdown preimage"):
        check_links(root)


def test_unregistered_document_does_not_inherit_an_origin(archived_notes):
    root, _, _, _ = archived_notes
    (root / "docs/ordinary.md").write_text("[Missing](missing.md)\n")
    assert check_links(root) == ["docs/ordinary.md: missing missing.md"]


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("path", "../outside.md", "inside the repository"),
        ("origin", "/outside.md", "inside the repository"),
        ("path", "rules/example/notes.md", "Only explicit archived Markdown"),
        ("origin", "rules/missing.md", "Missing canonical link origin"),
    ],
)
def test_origin_records_cannot_weaken_normal_link_validation(archived_notes, field, value, message):
    root, _, _, record = archived_notes
    record[field] = value
    (root / ORIGINS).write_text(json.dumps({"formatVersion": 1, "files": [record]}))
    with pytest.raises(ValueError, match=message):
        check_links(root)
