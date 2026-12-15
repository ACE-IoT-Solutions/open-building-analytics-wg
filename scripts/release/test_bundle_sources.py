"""Bundle reuse must reject data-only changes omitted from a runner source digest."""

from copy import deepcopy

import pytest

from scripts.release.metadata import unchanged_package_sources


def test_runtime_json_only_change_cannot_reuse_a_language_bundle():
    previous: dict = {
        "sourceFiles": {"packages/r/R/core.R": "same", "packages/r/inst/config.json": "old"},
        "versions": {"r": {"version": "0.1.0"}},
        "implementationDigests": {"r": "same"},
    }
    current = deepcopy(previous)
    unchanged_package_sources(previous, current, "r")
    current["sourceFiles"]["packages/r/inst/config.json"] = "changed"
    assert current["implementationDigests"] == previous["implementationDigests"]
    with pytest.raises(ValueError, match="source/data/metadata differs"):
        unchanged_package_sources(previous, current, "r")
