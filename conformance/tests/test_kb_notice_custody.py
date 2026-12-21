"""The full-Brick notice amendment cannot mask other protected metadata edits."""

from pathlib import Path

import pytest

from scripts import ocl_metadata_custody as custody

ROOT = Path(__file__).resolve().parents[2]
NOTICE = "docs/THIRD_PARTY_NOTICES.md"


@pytest.fixture
def context(tmp_path):
    for source in custody.custody_paths(ROOT):
        target = tmp_path / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
    target = tmp_path / NOTICE
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((ROOT / NOTICE).read_bytes())
    return tmp_path


def test_exact_notice_amendment_preserves_the_owned_historical_bytes(context):
    record = custody.inventory(context)[NOTICE]
    current = (context / NOTICE).read_bytes()
    prior = (context / custody.EVIDENCE / "after" / NOTICE).read_bytes()
    assert custody.before_brick_notice(current) == prior
    assert custody.preserves_metadata(context, NOTICE, record["before"])
    assert not custody.preserves_metadata(context, NOTICE, "0" * 64)


@pytest.mark.parametrize("mutation", ["space", "newline", "license", "unrelated", "alias"])
def test_other_notice_bytes_or_aliases_do_not_receive_the_exception(context, mutation):
    path = context / NOTICE
    body = path.read_bytes()
    if mutation == "alias":
        original = path.with_suffix(".original")
        path.rename(original)
        path.symlink_to(original)
    else:
        changed = {
            "space": body + b" ",
            "newline": body + b"\n",
            "license": body.replace(b"BSD-3-Clause", b"MIT", 1),
            "unrelated": body.replace(b"QUDT 3.4.0", b"QUDT 3.4.1", 1),
        }[mutation]
        assert changed != body
        path.write_bytes(changed)
        assert custody.before_brick_notice(changed) == changed
    assert not custody.preserves_metadata(
        context, NOTICE, custody.inventory(context)[NOTICE]["before"]
    )
