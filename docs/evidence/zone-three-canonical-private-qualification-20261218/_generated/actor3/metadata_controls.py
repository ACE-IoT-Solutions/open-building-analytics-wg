"""UNEXECUTED typed metadata controls, constructed only inside durable observation."""

from capture import observe, document
from compare import strict


class NoStringKey:
    def __init__(self):
        self.str_calls = 0

    def __str__(self):
        self.str_calls += 1
        raise AssertionError("configuration key must not be stringified")


class PoisonFrame:
    def __getattribute__(self, name):
        raise AssertionError("invalid configuration accessed frame: " + name)


def roles(hand, holder):
    if "typedBindingRecipe" in hand:
        recipe = hand["typedBindingRecipe"]
        if recipe["roleKey"] == "integer17":
            key = 17
        else:
            assert recipe["roleKey"] == "custom-hashable-key-with-str-raises"
            key = NoStringKey()
            holder.append(key)
        return {key: recipe["row"]}
    return hand["binding"] if "role" not in hand else {hand["role"]: hand["binding"]}


def counters(out, name, holder, hand):
    counts = [key.str_calls for key in holder]
    document(out / (name + ".key-str-calls.json"), {"calls": counts, "total": sum(counts)})
    if "expectedKeyStrCalls" in hand:
        assert sum(counts) == hand["expectedKeyStrCalls"]


def run_one(out, hand):
    from canonical_zone3 import binding
    from canonical_zone3.api import evaluate_frame
    from canonical_zone3.errors import AdmissionError

    name = "stage-" + hand["id"]
    common = dict(equipment_id="ZONE-1", equipment_kind="vav", poll_seconds=300)
    holder = []
    if "typedParameterRecipe" in hand:
        primitive = dict(
            hand=hand,
            call="canonical_zone3.api.evaluate_frame",
            rule="openfdd.zone-co2-hi",
            frame="PoisonFrame; no DataFrame",
            binding={"zone_air_co2": {"column": "co2", "unit": "1", "carrier": "numeric"}},
            params_by_rule_recipe={"openfdd.zone-co2-hi": hand["typedParameterRecipe"]},
            **common,
        )

        def parameter():
            key = NoStringKey()
            holder.append(key)
            return evaluate_frame(
                primitive["rule"],
                PoisonFrame(),
                binding=primitive["binding"],
                params_by_rule={primitive["rule"]: {key: hand["typedParameterRecipe"]["value"]}},
                **common,
            )

        actual = observe(out, name, primitive, parameter)
        counters(out, name, holder, hand)
        strict(actual, hand["expected"])
        return

    def metadata():
        try:
            return binding.validate(roles(hand, holder))
        except AdmissionError as error:
            return error.envelope()

    result = observe(
        out, name, {"call": "canonical_zone3.binding.validate", "hand": hand}, metadata
    )
    counters(out, name, holder, hand)
    if "expected" not in hand:
        strict(result, roles(hand, []))
        return
    strict(result, hand["expected"])
    holder = []

    def poison():
        api_roles = roles(hand, holder)
        api_roles["zone_air_co2"] = {"column": "co2", "unit": "1", "carrier": "numeric"}
        return evaluate_frame("openfdd.zone-co2-hi", PoisonFrame(), binding=api_roles, **common)

    name = "poison-" + hand["id"]
    primitive = dict(
        call="canonical_zone3.api.evaluate_frame",
        hand=hand,
        extraBinding={"zone_air_co2": {"column": "co2", "unit": "1", "carrier": "numeric"}},
        rule="openfdd.zone-co2-hi",
        frame="PoisonFrame; no DataFrame",
        **common,
    )
    actual = observe(out, name, primitive, poison)
    counters(out, name, holder, hand)
    strict(actual, hand["expected"])
