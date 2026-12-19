"""UNEXECUTED successor5 typed signal union controls; independent frozen literals."""

import json
import math
import struct
from pathlib import Path
from capture import observe, document
from compare import strict

AUTHORITY = Path("/tmp/oba-zone3-successor5-preedit-20261218/SIGNAL-VARIANT-HAND9.json")


def check(series, tags):
    import numpy as np

    assert len(series) == len(tags)
    for i, tag in enumerate(tags):
        value = series.iloc[i]
        if tag["kind"] == "boolean":
            wanted = np.bool_ if tag.get("scalarClass") == "numpy.bool_" else bool
            assert type(value) is wanted
            assert bool(value) is tag["value"]
        elif tag["kind"] == "null":
            assert value is None
        elif tag["kind"] == "string":
            assert type(value) is str and value == tag["codepoints"]
        elif tag["kind"] == "semantic-missing" or tag.get("value") == "NaN":
            assert math.isnan(value)
        else:
            assert struct.pack(">d", value).hex() == tag["binary64Bits"]


def run(out):
    import numpy as np
    import pandas as pd
    from canonical_zone3 import binding, numeric

    for hand in json.loads(AUTHORITY.read_text())["cases"]:
        role = (
            "supply_fan_operating_status"
            if hand["carrier"] == "signal"
            else "zone_air_relative_humidity"
        )
        commissioned = {
            role: dict(
                column="x",
                unit=hand["unit"],
                sourceUnit=hand["sourceUnit"],
                carrier=hand["carrier"],
            )
        }
        primitive = dict(
            hand=hand,
            call="binding.validate then binding.apply",
            binding=commissioned,
            index=dict(className="RangeIndex", start=0, stop=len(hand["input"]), step=1, name=None),
            series=dict(name="x", dtype=hand["inputDtype"]),
        )

        def apply():
            values = []
            for tag in hand["input"]:
                if tag["kind"] == "boolean":
                    value = (
                        np.bool_(tag["value"])
                        if tag.get("scalarClass") == "numpy.bool_"
                        else tag["value"]
                    )
                elif tag["kind"] == "null":
                    value = None
                elif tag["kind"] == "string":
                    value = tag["codepoints"]
                elif "binary64Bits" in tag:
                    value = struct.unpack(">d", bytes.fromhex(tag["binary64Bits"]))[0]
                else:
                    assert tag["value"] == "NaN"
                    value = float("nan")
                values.append(value)
            frame = pd.DataFrame({"x": pd.Series(values, dtype=hand["inputDtype"], name="x")})
            bound, carriers = binding.apply(frame, binding.validate(commissioned))
            return dict(raw=frame, bound=bound, carriers=carriers)

        name = "signal-" + hand["id"]
        actual = observe(out, name, primitive, apply)
        raw, bound = actual["raw"]["x"], actual["bound"]
        check(raw, hand["input"])
        assert str(raw.dtype) == hand["inputDtype"]
        assert str(bound[role].dtype) == hand["expectedEffectiveDtype"]
        check(bound[role], hand["expectedEffective"])
        assert bound.index.equals(raw.index)
        witnesses = bound.attrs["_canonical_unit_witnesses"]
        assert (role in witnesses) is hand["expectedUnitWitness"]
        if hand["expectedUnitWitness"]:
            witness = witnesses[role]
            check(witness["original"], hand["input"])
            assert str(witness["original"].dtype) == hand["inputDtype"]
            assert witness["original"].index.equals(raw.index)
            check(witness["effective"], hand["expectedEffective"])
            assert str(witness["effective"].dtype) == hand["expectedEffectiveDtype"]
            assert witness["sourceUnit"] == hand["sourceUnit"]
            assert witness["canonicalUnit"] == hand["unit"]
            assert witness["operation"] == "divide100"
            strict(
                bound.attrs["_canonical_conversion_reasons"][role].tolist(), hand["expectedReasons"]
            )
        prepared = observe(
            out,
            name + "-semantic",
            dict(
                call="numeric.prepare",
                frameProvenance=dict(
                    artifact=name + ".opaque.pickle", selector=["actual", "bound"]
                ),
                carriers=actual["carriers"],
                index=primitive["index"],
                frameDtypes={role: str(bound[role].dtype)},
                binding=commissioned,
            ),
            lambda: numeric.prepare(bound, actual["carriers"]),
        )
        check(prepared[role], hand["expectedEffective"])
        assert str(prepared[role].dtype) == hand["expectedEffectiveDtype"]
        assert prepared.index.equals(raw.index)
        strict(prepared.attrs["_canonical_numeric_reasons"][role].tolist(), hand["expectedReasons"])
        if "expectedLaterStrictGtPoint05" in hand:
            strict((prepared[role] > 0.05).tolist(), hand["expectedLaterStrictGtPoint05"])
    document(out / "signal9.json", {"result": "PASS", "cases": 9})
