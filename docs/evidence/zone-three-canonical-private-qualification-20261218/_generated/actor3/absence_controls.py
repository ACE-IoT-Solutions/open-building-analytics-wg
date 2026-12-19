"""UNEXECUTED5 absent/present-null controls with unchanged authority whole records."""

import hashlib
import json
from pathlib import Path
from actor import frame
from capture import observe, document
from compare import check, strict

AUTHORITY = Path("/tmp/oba-zone3-successor5-preedit-20261218/ABSENCE-HAND5.json")
BASE = Path(__file__).parent


def run(out, canonical_results):
    import pandas as pd
    from canonical_zone3 import binding, numeric
    from canonical_zone3.api import evaluate_frame

    recipes = json.loads((BASE / "BINDING-RECIPES.json").read_text())["cases"]
    for control in json.loads(AUTHORITY.read_text())["cases"]:
        reference = control["wholeBodyReference"]
        path = Path(reference["authorityPath"])
        assert hashlib.sha256(path.read_bytes()).hexdigest() == reference["authoritySha256"]
        hand = next(
            c for c in json.loads(path.read_text())["cases"] if c["id"] == reference["caseId"]
        )
        encoded = json.dumps(hand, sort_keys=True, separators=(",", ":")).encode()
        assert hashlib.sha256(encoded).hexdigest() == reference["caseCanonicalJSONSha256"]
        commissioned = {
            role: dict(
                column=role,
                unit="degC" if role == "zone_air_temperature" else "1",
                carrier="opaque"
                if role == "occupancy_status"
                else "signal"
                if role in ("supply_fan_operating_status", "supply_fan_command")
                else "numeric",
            )
            for role in control["bindings"]
        }
        additions = control.get("physicalFrameAdditions", {})
        primitive = dict(
            control=control,
            authorityInput=hand["input"],
            binding=commissioned,
            call="binding.validate, binding.apply, numeric.prepare",
            constructor=dict(
                index="exact authority indexSeconds/indexName, UTC epoch",
                dtype="object per Series",
                seriesName=None,
                additions="singleton literal is fill across exact authority row count",
                authorityRowCount=len(hand["input"]["rows"]),
            ),
        )
        holder = {}

        def construct():
            source = frame(pd, hand["input"])
            for role, values in additions.items():
                assert len(values) == 1
                source[role] = pd.Series(
                    [values[0]] * len(source), index=source.index, dtype=object
                )
            holder["source"] = source
            bound, carriers = binding.apply(source, binding.validate(commissioned))
            prepared = numeric.prepare(bound, carriers)
            return dict(source=source, bound=bound, carriers=carriers, prepared=prepared)

        actual = observe(out, "absence-" + control["id"], primitive, construct)
        bound, prepared = actual["bound"], actual["prepared"]
        strict(list(bound.columns), control["effective"])
        strict(list(actual["carriers"]), control["expectedCarrierKeys"])
        strict(list(bound.attrs["role_units"]), control["expectedRoleUnitKeys"])
        strict(bound.attrs["_canonical_binding"], commissioned)
        missing = control["missing"]
        strict(
            [r for r in missing if r in bound.attrs["_canonical_unit_witnesses"]],
            control["expectedAbsentConversionWitnessKeys"],
        )
        strict(
            [r for r in missing if r in prepared.attrs["_canonical_numeric_reasons"]],
            control["expectedAbsentNumericReasonKeys"],
        )
        distinct = bool(additions) or commissioned != recipes[hand["id"]]["binding"]
        if not distinct:
            reused = canonical_results[hand["id"]]
            check(reused, hand, holder["source"].index)
            document(
                out / ("absence-" + control["id"] + ".whole-reuse.json"),
                dict(actualProvenance=hand["id"] + ".opaque.pickle", result="PASS"),
            )
            continue
        name = "absence-whole-api-" + control["id"]
        kwargs = dict(
            binding=commissioned,
            params_by_rule={hand["rule"]: hand["input"]["parameters"]},
            equipment_id="ZONE-1",
            equipment_kind=hand["input"]["equipmentKind"],
            equipment_type=hand["input"]["equipmentType"],
            poll_seconds=hand["input"]["pollSeconds"],
            apply_quality=hand["input"]["applyQuality"],
        )
        result = observe(
            out,
            name,
            dict(
                primitive=primitive,
                call="canonical_zone3.api.evaluate_frame",
                rule=hand["rule"],
                sourceProvenance="absence-" + control["id"] + ".opaque.pickle; "
                "source selector actual/source, constructed by exact declared recipe",
                kwargs=kwargs,
            ),
            lambda: evaluate_frame(hand["rule"], holder["source"], **kwargs),
        )
        check(result, hand, holder["source"].index)
        if type(control["quality"]) is dict:
            q = result["metrics"]["quality"]
            strict(q["valid_sample_count"], control["quality"]["valid_sample_count"])
            strict(q["invalid_sample_count"], control["quality"]["invalid_sample_count"])
            strict(list(q["roles"]), control["quality"]["roles"])
            strict(result["status"], control["quality"]["resultStatus"])
    document(out / "absence5.json", {"result": "PASS", "cases": 5, "additionalWholeAPIcalls": 3})
