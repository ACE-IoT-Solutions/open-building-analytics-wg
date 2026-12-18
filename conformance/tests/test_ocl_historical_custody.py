"""Exact OCL metadata custody cannot exempt arbitrary global-file changes."""

from pathlib import Path
import shutil

import pytest

from scripts import ocl_metadata_custody as custody
from scripts.schedule_runtime_metadata import validate_custody

ROOT = Path(__file__).resolve().parents[2]
ROWS = tuple(custody.inventory(ROOT).values())


@pytest.fixture
def repository(tmp_path):
    for source in custody.custody_paths(ROOT):
        target = tmp_path / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    for row in ROWS:
        target = tmp_path / row["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((tmp_path / custody.EVIDENCE / "after" / row["path"]).read_bytes())
    return tmp_path


@pytest.mark.parametrize("row", ROWS, ids=lambda row: row["path"])
def test_only_known_original_and_current_transition_are_preserved(repository, row):
    assert custody.preserves_metadata(repository, row["path"], row["before"])
    assert not custody.preserves_metadata(repository, row["path"], "0" * 64)
    (repository / row["path"]).write_bytes(
        (repository / custody.EVIDENCE / "before" / row["path"]).read_bytes()
    )
    assert not custody.preserves_metadata(repository, row["path"], row["before"])


@pytest.mark.parametrize("row", ROWS, ids=lambda row: row["path"])
@pytest.mark.parametrize("mutation", ("current", "before", "after", "index", "missing", "alias"))
def test_unreviewed_or_borrowed_metadata_does_not_receive_exception(repository, row, mutation):
    path = repository / row["path"]
    if mutation in {"before", "after"}:
        path = repository / custody.EVIDENCE / mutation / row["path"]
    elif mutation == "index":
        path = repository / custody.EVIDENCE / "proposal.json"
    if mutation in {"missing", "alias"}:
        path.unlink()
        if mutation == "alias":
            path.symlink_to(ROOT / row["path"])
    else:
        path.write_bytes(path.read_bytes() + b" ")
    assert not custody.preserves_metadata(repository, row["path"], row["before"])


def test_unknown_global_path_is_never_exempted(repository):
    assert not custody.preserves_metadata(repository, "spec/sources.json", "0" * 64)


def test_actual_schedule_history_preserves_the_reviewed_global_metadata():
    assert validate_custody(ROOT) == []
