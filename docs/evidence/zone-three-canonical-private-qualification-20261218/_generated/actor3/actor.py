"""UNEXECUTED. Root GO required. Canonical27 only; remaining stages explicitly held."""

import json
import sys
from pathlib import Path

from capture import document, observe
from compare import check

BASE = Path(__file__).parent


def decode(value):
    if type(value) is dict:
        if value.get("kind") == "number":
            import struct

            return struct.unpack(">d", bytes.fromhex(value["float64Bits"]))[0]
        if value.get("kind") == "string":
            return value["value"]
        return {k: decode(v) for k, v in value.items()}
    if type(value) is list:
        return [decode(v) for v in value]
    return value


def frame(pd, recipe):
    from datetime import datetime, timedelta, timezone

    index = pd.DatetimeIndex(
        [
            datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=s)
            for s in recipe["indexSeconds"]
        ],
        name=recipe.get("indexName"),
        dtype="datetime64[us, UTC]",
    )
    # Preserve individual typed cells: no blanket float coercion, especially W4.
    rows = decode(recipe["rows"])
    roles = list(dict.fromkeys(k for row in rows for k in row))
    columns = {
        role: pd.Series([r.get(role) for r in rows], index=index, dtype=object) for role in roles
    }
    return pd.DataFrame(columns, index=index)


def run(out):
    results = {}
    import pandas as pd
    from canonical_zone3.api import evaluate_frame

    recipes = json.loads((BASE / "BINDING-RECIPES.json").read_text())
    for filename in ("HAND21.json", "WEATHER-AUX-QUALITY-HAND6.json"):
        for hand in json.loads((Path(recipes["handRoot"]) / filename).read_text())["cases"]:
            name = hand["id"].replace("/", "_")
            inp = hand["input"]
            recipe = recipes["cases"][hand["id"]]
            holder = {}

            def call():
                source = frame(pd, inp)
                holder["index"] = source.index
                weather = frame(pd, inp["weather"]) if "weather" in inp else None
                return evaluate_frame(
                    hand["rule"],
                    source,
                    binding=recipe["binding"],
                    params_by_rule={hand["rule"]: inp["parameters"]},
                    weather_frame=weather,
                    weather_binding=recipe.get("weatherBinding"),
                    equipment_id="ZONE-1",
                    equipment_kind=inp["equipmentKind"],
                    equipment_type=inp["equipmentType"],
                    poll_seconds=inp["pollSeconds"],
                    apply_quality=inp["applyQuality"],
                )

            actual = observe(
                out,
                name,
                dict(
                    input=inp,
                    bindingRecipe=recipe,
                    rule=hand["rule"],
                    equipmentId="ZONE-1",
                    constructorRecipe=dict(
                        index="DatetimeIndex of UTC1970epoch plus indexSeconds, name=input.indexName, declared input storage dtype datetime64[us, UTC]",
                        columns="union of literal row keys, insertion order",
                        dtype="object per Series",
                        seriesName=None,
                        weather="same constructor recipe using input.weather if present",
                    ),
                ),
                call,
            )
            check(actual, hand, holder["index"])
            results[hand["id"]] = actual
            document(out / (name + ".comparison.json"), {"result": "PASS"})
    document(
        out / "canonical27.json",
        {"result": "PASS", "cases": 27, "wholeQualification": "PENDING_STAGE_TRANSPORT_WEATHER"},
    )

    return results


if __name__ == "__main__":
    # Launcher verifies manifest and captures unconditional custody around this process.
    run(Path(sys.argv[1]))
