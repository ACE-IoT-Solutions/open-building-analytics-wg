"""UNEXECUTED: exactly2 candidate vector calls against17 independently matched operands."""

import json
import math
import struct
from pathlib import Path
from capture import observe, document

INPUT = Path("/tmp/oba-zone-three-weather-oracle-proposal-20261218/actor-freeze2/INPUTS.json")
SELECTOR = Path("/tmp/oba-zone-three-weather-parent-saved-review-20261218/receipt.json")
SAVED = Path("/tmp/oba-zone-three-weather-formula-oracle-successor2-first-20261218")


def run(out):
    import pandas as pd
    from canonical_zone3.weather import dewpoint, wetbulb

    selector = json.loads(SELECTOR.read_text())["finiteHumidityInputIds"]
    raw = json.loads(INPUT.read_text())["cases"]
    selected = [c for c in raw if c["id"] in selector]
    assert len(selected) == 17
    assert set(selector) == {c["id"] for c in selected}
    for name, function, original in [
        ("dewpoint", dewpoint, "dewpoint_c_from_db_rh"),
        ("wetbulb", wetbulb, "wetbulb_c_stull"),
    ]:
        primitive = {
            "selectedInputRows": selected,
            "index": [c["index"] for c in selected],
            "indexName": "oracle_row",
            "dtype": "float64",
            "temperatureName": "dry_bulb_c",
            "humidityName": "rh_pct",
        }

        def call():
            index = pd.Index(primitive["index"], name="oracle_row")

            def series(key, column_name):
                values = [
                    struct.unpack(">d", bytes.fromhex(c[key]["float64Bits"]))[0] for c in selected
                ]
                return pd.Series(values, index=index, dtype="float64", name=column_name)

            return function(
                series("canonicalTemperature", "dry_bulb_c"), series("canonicalRH", "rh_pct")
            )

        actual = observe(out, "weather-" + name, primitive, call)
        saved = json.loads((SAVED / original / "returned.json").read_text())
        assert str(actual.dtype) == saved["dtype"]
        assert actual.name == saved["name"]
        assert actual.index.name == saved["indexName"]
        assert actual.index.tolist() == primitive["index"]
        assert len(actual) == 17
        for value, hand in zip(actual.tolist(), selected):
            expected = saved["values"][hand["index"]]
            if expected["class"] == "NaN":
                assert math.isnan(value)
            else:
                assert struct.pack(">d", value).hex() == expected["bits"], hand["id"]
        document(out / ("weather-" + name + ".comparison.json"), {"result": "PASS", "rows": 17})
