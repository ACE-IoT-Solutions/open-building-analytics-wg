"""UNEXECUTED adapters for independently frozen39+9 stage controls."""

import json
import math
import struct
from pathlib import Path
from capture import observe, document
from compare import strict


def cells(values, expected):
    assert len(values) == len(expected)
    for value, tag in zip(values, expected):
        if tag["kind"] == "semantic-missing":
            assert math.isnan(value)
        elif tag["kind"] == "missing":
            assert value is None
        elif tag["kind"] == "boolean":
            assert type(value) is bool and value is tag["value"]
        else:
            assert type(value) is float
            assert struct.pack(">d", value).hex() == tag["float64Bits"]


def decode(tag):
    if tag["kind"] == "number":
        return struct.unpack(">d", bytes.fromhex(tag["float64Bits"]))[0]
    if tag["kind"] == "boolean":
        return tag["value"]
    if tag["kind"] in ("missing", "null"):
        return None
    return float("nan")


def run(out, source):
    import pandas as pd
    from canonical_zone3 import numeric, quality, plots
    from metadata_controls import run_one

    controls = Path(source) / "controls"
    total = 0
    for folder, filename in [
        ("binding-controls-before-successor3", "BINDING-HAND17.json"),
        ("config-type-controls-before-successor3", "CONFIG-TYPE-HAND11.json"),
        ("quantity-type-controls-before-successor3", "HAND-QUANTITY2.json"),
    ]:
        for hand in json.loads((controls / folder / filename).read_text())["cases"]:
            run_one(out, hand)
            total += 1
    carrier_file = controls / "carrier-controls-before-successor3/HAND-CARRIER5.json"
    for hand in json.loads(carrier_file.read_text())["cases"]:

        def prepare():
            role = "supply_fan_operating_status" if hand["carrier"] == "signal" else "zone_air_co2"
            source_frame = pd.DataFrame(
                {role: pd.Series([decode(t) for t in hand["inputCells"]], dtype=hand["inputDtype"])}
            )
            return numeric.prepare(source_frame, {role: hand["carrier"]})

        primitive = dict(
            hand=hand,
            call="canonical_zone3.numeric.prepare",
            frameRecipe=dict(
                index="RangeIndex(start0,stop=len(inputCells),step1,nameNone)",
                column="supply_fan_operating_status"
                if hand["carrier"] == "signal"
                else "zone_air_co2",
                seriesName=None,
                dtype=hand["inputDtype"],
                cells=hand["inputCells"],
            ),
            carriersRecipe=hand["carrier"],
        )
        actual = observe(out, "stage-" + hand["id"], primitive, prepare)
        role = actual.columns[0]
        assert str(actual[role].dtype) == hand["expectedDtype"]
        cells(actual[role].tolist(), hand["expectedCells"])
        strict(actual.attrs["_canonical_numeric_reasons"][role].tolist(), hand["expectedReasons"])
        original = actual.attrs["_canonical_original_carriers"][role]
        assert str(original.dtype) == hand["expectedOriginalCarrierDiagnostics"]["dtype"]
        cells(original.tolist(), hand["expectedOriginalCarrierDiagnostics"]["cells"])
        for physical_role in hand["expectedAfterPhysicalQuality"]["roles"]:
            normalized = observe(
                out,
                "quality-" + hand["id"] + "-" + physical_role,
                dict(
                    call="canonical_zone3.quality.normalize",
                    hand=hand,
                    role=physical_role,
                    rawSeriesProvenance=dict(
                        opaqueArtifact="stage-" + hand["id"] + ".opaque.pickle",
                        selector=["actual", role],
                        dtype=str(actual[role].dtype),
                        name=actual[role].name,
                        index=dict(
                            className=type(actual.index).__name__,
                            dtype=str(actual.index.dtype),
                            name=actual.index.name,
                            labels=actual.index.tolist(),
                        ),
                    ),
                    semanticSeries=dict(
                        values=actual.attrs["_canonical_numeric_reasons"][role].tolist(),
                        dtype="object",
                        name=actual.attrs["_canonical_numeric_reasons"][role].name,
                        index="same as rawSeriesProvenance",
                    ),
                    binding={"unit": "1", "carrier": hand["carrier"]},
                ),
                lambda: quality.normalize(
                    actual[role],
                    physical_role,
                    actual.attrs["_canonical_numeric_reasons"][role],
                    {"unit": "1", "carrier": hand["carrier"]},
                ),
            )
            assert str(normalized[0].dtype) == hand["expectedAfterPhysicalQuality"]["dtype"]
            cells(normalized[0].tolist(), hand["expectedAfterPhysicalQuality"]["cells"])
        total += 1
    plot_cases = json.loads(
        (controls / "plot-controls-extended-before-successor3/HAND-PLOT3.json").read_text()
    )["cases"]
    derived = json.loads(
        (controls / "plot-type-control-before-successor3/HAND-DERIVED-PLOT1.json").read_text()
    )
    plot_cases.append(
        dict(
            id=derived["id"],
            inputColumns=derived["input"]["semanticColumns"],
            required=derived["input"]["required"],
            expectedPlots=derived["expectedPlots"],
        )
    )
    for hand in plot_cases:

        def selected():
            frame = pd.DataFrame(
                {
                    r: pd.Series(
                        [decode(t) for t in vals],
                        dtype=hand.get("inputDtypes", {}).get(r, "float64"),
                    )
                    for r, vals in hand["inputColumns"].items()
                }
            )
            return plots.selected(frame, hand["required"])

        primitive = dict(
            call="canonical_zone3.plots.selected",
            hand=hand,
            index="RangeIndex(start0,stop=columnLength,step1,nameNone)",
            seriesNames=None,
            inputDtypes={
                r: hand.get("inputDtypes", {}).get(r, "float64") for r in hand["inputColumns"]
            },
        )
        actual = observe(out, "stage-" + hand["id"], primitive, selected)
        assert actual.keys() == hand["expectedPlots"].keys()
        for role, expected in hand["expectedPlots"].items():
            assert str(actual[role].dtype) == expected["dtype"]
            strict(
                [None if type(v) is float and math.isnan(v) else v for v in actual[role].tolist()],
                expected["values"],
            )
            if "name" in expected:
                strict(actual[role].name, expected["name"])
        total += 1
    negative = json.loads(
        (controls / "negative-controls-before-successor4/HAND-NEGATIVE9.json").read_text()
    )["cases"]
    for hand in negative:

        def normalize():
            series = pd.Series(hand["inputValues"], dtype=hand["inputDtype"])
            semantic = pd.Series(hand["semanticReasons"], dtype=object)
            return quality.normalize(series, hand["role"], semantic, hand["binding"])

        primitive = dict(
            call="canonical_zone3.quality.normalize",
            hand=hand,
            rawSeries=dict(values=hand["inputValues"], dtype=hand["inputDtype"], name=None),
            semanticSeries=dict(values=hand["semanticReasons"], dtype="object", name=None),
            index="RangeIndex(start0,stop=len(inputValues),step1,nameNone)",
            binding=hand["binding"],
            role=hand["role"],
        )
        actual = observe(out, "stage-" + hand["id"], primitive, normalize)
        strict(
            [None if type(v) is float and math.isnan(v) else v for v in actual[0].tolist()],
            hand["expectedNormalizedValues"],
        )
        strict(actual[1].tolist(), hand["expectedValid"])
        strict(actual[2]["reason_counts"], hand["expectedReasonCounts"])
        strict(actual[2]["valid_sample_count"], hand["expectedValidCount"])
        strict(actual[2]["invalid_sample_count"], hand["expectedInvalidCount"])
        total += 1
    assert total == 48
    document(out / "stages48.json", {"result": "PASS", "cases": total})
