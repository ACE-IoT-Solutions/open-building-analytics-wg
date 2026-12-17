"""Selected Source runtime metadata must invalidate only its native target."""

from pathlib import Path

import pytest
from conformance.provenance import corpus_digest


@pytest.mark.parametrize(
    ("language", "relative"),
    [
        ("python", "src/open_building_analytics/openfdd_profile/bindings.json"),
        ("python", "src/open_building_analytics/openfdd_profile/provenance.json"),
        ("rust", "crates/oba-rules/src/openfdd_profile/bindings.json"),
        ("rust", "crates/oba-rules/src/openfdd_profile/provenance.json"),
        ("sql", "openfdd_profile/registry.json"),
        ("r", "inst/openfdd-profile/bindings.json"),
        *[
            ("r", f"inst/source-screening/{name}.json")
            for name in (
                "manifest",
                "ahu-ducthi",
                "ahu-satdev",
                "ahu-simul",
                "cmd-1",
                "dmp-1",
                "vlv-1",
            )
        ],
        ("axon", "native/openfdd_profile/bindings.json"),
        *[
            (
                "sql",
                path.relative_to(Path(__file__).resolve().parents[2] / "packages/sql").as_posix(),
            )
            for path in sorted(
                (
                    Path(__file__).resolve().parents[2] / "packages/sql/openfdd_profile/upstream"
                ).rglob("*.json")
            )
        ],
    ],
)
def test_source_runtime_json_changes_target_digest(tmp_path: Path, language, relative):
    path = tmp_path / "packages" / language / relative
    path.parent.mkdir(parents=True)
    path.write_text('{"binding": 1}')
    before = {
        name: corpus_digest(tmp_path, name) for name in ["python", "rust", "sql", "r", "axon"]
    }
    path.write_text('{"binding": 2}')
    after = {name: corpus_digest(tmp_path, name) for name in before}
    assert after[language] != before[language]
    for other in set(before) - {language}:
        assert after[other] == before[other]
