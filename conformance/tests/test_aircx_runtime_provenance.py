"""Only actual optional C6 runtime JSON affects a language-specific source digest."""

from pathlib import Path
import pytest
from conformance.provenance import corpus_digest


@pytest.mark.parametrize(
    "language,directory,names",
    [
        (
            "rust",
            "packages/rust/crates/oba-rules/src/aircx/data",
            ["conditions.json", "binding.json", "defaults.json"],
        ),
        (
            "python",
            "packages/python/src/open_building_analytics/aircx",
            ["_condition_data.json", "_parameter_data.json"],
        ),
    ],
)
def test_c6_runtime_json_is_exactly_scoped(tmp_path: Path, language, directory, names):
    (tmp_path / "spec").mkdir()
    (tmp_path / "rules").mkdir()
    parent = tmp_path / directory
    parent.mkdir(parents=True)
    absent = corpus_digest(tmp_path, language)
    for name in names:
        path = parent / name
        before = corpus_digest(tmp_path, language)
        path.write_text("{}")
        assert corpus_digest(tmp_path, language) != before
    present = corpus_digest(tmp_path, language)
    assert present != absent
    for name in ["input.json", "peer-control-inputs.json", "scalar-default-controls.json"]:
        (parent / name).write_text('{"not-runtime": true}')
    assert corpus_digest(tmp_path, language) == present
    foreign = "python" if language == "rust" else "rust"
    assert corpus_digest(tmp_path, foreign) == absent


def test_common_literal_decoder_is_optional_and_pinned(tmp_path):
    (tmp_path / "spec").mkdir()
    (tmp_path / "rules").mkdir()
    directory = tmp_path / "conformance"
    directory.mkdir()
    before = {lang: corpus_digest(tmp_path, lang) for lang in (None, "rust", "python")}
    helper = directory / "aircx.py"
    helper.write_text("# literal decoder v1\n")
    first = {lang: corpus_digest(tmp_path, lang) for lang in before}
    assert all(first[lang] != before[lang] for lang in before)
    helper.write_text("# literal decoder v2\n")
    assert all(corpus_digest(tmp_path, lang) != first[lang] for lang in before)
    helper.unlink()
    assert all(corpus_digest(tmp_path, lang) == before[lang] for lang in before)
