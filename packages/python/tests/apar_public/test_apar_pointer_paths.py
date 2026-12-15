"""Pre-evaluation Root/Spec API facts: dynamic JSONPointer segments must be escaped."""

import json
from pathlib import Path

import pytest

from open_building_analytics import APARError, run

ROOT = Path(__file__).resolve().parents[4]
CASE = json.loads((ROOT / "rules/apar/r04/vectors/fault/case.json").read_text())


@pytest.mark.parametrize("key, escaped", [("a/b~c", "a~1b~0c"), ("/", "~1"), ("~", "~0")])
@pytest.mark.parametrize("target", ["parameter", "binding"])
def test_dynamic_error_segments_are_exact_jsonpointers(key, escaped, target):
    params, binding = {}, dict(CASE["aparBinding"])
    if target == "parameter":
        params[key] = 1
        path = "/parameters/" + escaped
    else:
        binding[key] = 1
        path = "/" + escaped
    with pytest.raises(APARError) as caught:
        run("apar.r04", None, params, apar_binding=binding)
    assert (caught.value.code, caught.value.path) == ("invalid_configuration", path)
