"""Synthetic origin carriers only; no SDK or scientific imports."""

import json
from pathlib import Path
import sys
import types

sys.path.insert(0, str(Path(__file__).parent))


def main():
    from origin_observer import record_origins, validate_origins

    output = Path(sys.argv[1])
    output.mkdir(exist_ok=False)
    site = output / "installed"
    site.mkdir()
    regular = types.SimpleNamespace(
        __file__=str(site / "module.py"),
        __spec__=types.SimpleNamespace(submodule_search_locations=None),
    )
    namespace = types.SimpleNamespace(
        __file__=None,
        __spec__=types.SimpleNamespace(submodule_search_locations=[str(site / "rules")]),
        __path__=[str(site / "rules")],
    )
    rows = record_origins(
        {"open_building_analytics": regular, "open_building_analytics.rules": namespace}
    )
    (output / "actual-first.json").write_text(json.dumps(rows, indent=2) + "\n")
    assert rows["open_building_analytics.rules"]["file"] is None
    validate_origins(rows, site)
    outside = types.SimpleNamespace(
        __file__=None,
        __spec__=types.SimpleNamespace(submodule_search_locations=[str(output / "outside")]),
        __path__=[str(site / "rules")],
    )
    missing = types.SimpleNamespace(__file__=None, __spec__=None)
    for label, value in [("outside-location", outside), ("missing-locations", missing)]:
        raw = record_origins({"open_building_analytics.rules": value})
        (output / (label + ".json")).write_text(json.dumps(raw, indent=2) + "\n")
        try:
            validate_origins(raw, site)
        except AssertionError:
            pass
        else:
            raise AssertionError("Synthetic malformed ownership accepted")
    (output / "complete.json").write_text('{"syntheticOnly":true,"controls":3,"sdkImports":0}\n')


if __name__ == "__main__":
    main()
