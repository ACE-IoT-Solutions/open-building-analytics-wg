"""Configuration-only pointer regression; no numerical evaluator or expected arrays."""

import pytest
from open_building_analytics.source_screening.contracts import (
    ScreeningError,
    definition,
    parameters,
)


@pytest.mark.parametrize(
    "name,expected",
    [("a/b~c", "/params/a~1b~0c"), ("plain", "/params/plain"), ("~/", "/params/~0~1")],
)
def test_unknown_parameter_pointer(name, expected):
    with pytest.raises(ScreeningError) as failure:
        parameters(definition("openfdd.cmd-1"), {name: 1})
    assert failure.value.code == "invalid_parameter"
    assert failure.value.path == expected
