"""Public mapping controls outside the unchanged101 scientific expectations."""

import pytest

from open_building_analytics.minimum_oa.errors import source_failure


@pytest.mark.parametrize("code", ["float_overflow", "float_underflow"])
def test_only_proven_float_failures_map_to_source_numeric_state(code):
    value = source_failure(code)
    assert value.code == "source_execution_error"
    assert value.path == ""
    assert value.message == "Source float8 arithmetic is not representable."
    assert value.source_sql_state == "22003"


@pytest.mark.parametrize("code", ["numeric_profile_limit", "division_by_zero"])
def test_unproved_codec_failure_is_an_internal_invariant(code):
    with pytest.raises(RuntimeError, match="Unsupported OA-1 source codec invariant"):
        source_failure(code)
