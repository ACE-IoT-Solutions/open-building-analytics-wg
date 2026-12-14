"""Immutable source-profile teaching metadata cannot reconfigure trusted SQL bindings."""

import copy
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from packages.sql.openfdd_profile.binding import validate_card  # noqa: E402
from packages.sql.openfdd_profile.source import registry  # noqa: E402
from packages.sql.openfdd_profile.transport import ProfileError  # noqa: E402

PROFILES = registry()["rules"]


@pytest.mark.parametrize("profile", PROFILES, ids=[p["cardId"] for p in PROFILES])
def test_all_fifteen_original_metadata_bindings(profile):
    card = json.loads(
        (ROOT / f"rules/openfdd/{profile['cardId'].split('.')[-1]}/card.yaml").read_text()
    )
    original = copy.deepcopy(card)
    validate_card(card, profile)
    assert card == original


@pytest.mark.parametrize(
    "mutation",
    [
        "required-missing",
        "required-unknown",
        "required-duplicate",
        "optional-missing",
        "optional-unknown",
        "optional-duplicate",
        "role-unit",
        "parameters-missing",
        "parameters-unknown",
        "parameters-duplicate",
        "parameter-unit",
        "parameter-default",
        "parameter-min",
        "parameter-max",
        "parameter-bool",
        "wrong-family",
        "wrong-rule",
        "wrong-profile",
        "wrong-source",
        "wrong-poll-binding",
        "mixed-pipeline",
    ],
)
def test_untrusted_binding_changes_are_refused(mutation):
    profile = PROFILES[0]
    card = json.loads((ROOT / "rules/openfdd/fc1/card.yaml").read_text())
    if mutation.startswith(("required-", "optional-")):
        kind, change = mutation.split("-")
        values = card["roles"][kind]
        if change == "missing":
            values.pop()
        elif change == "unknown":
            values[0]["name"] = "not_this_equipment_role"
        else:
            values[1]["name"] = values[0]["name"]
    elif mutation == "role-unit":
        card["roles"]["required"][0]["unit"] = "kPa"
    elif mutation.startswith("parameters-"):
        change = mutation.split("-")[1]
        if change == "missing":
            card["parameters"].pop()
        elif change == "unknown":
            card["parameters"][0]["name"] = "wire_literal_bypass"
        else:
            card["parameters"][1]["name"] = card["parameters"][0]["name"]
    elif mutation.startswith("parameter-"):
        field = mutation.split("-")[1]
        if field == "unit":
            card["parameters"][0]["unit"] = "min"
        elif field == "bool":
            card["parameters"][0]["min"] = False
        else:
            card["parameters"][0][field] += 1
    elif mutation == "wrong-family":
        card["family"] = "g36"
    elif mutation == "wrong-rule":
        card["id"] = "openfdd.fc2"
    elif mutation == "wrong-profile":
        card["pipeline"]["profile"]["id"] = "future-profile"
    elif mutation == "wrong-source":
        card["pipeline"]["profile"]["sourceRuleId"] = "FC2"
    elif mutation == "wrong-poll-binding":
        card["pipeline"]["profile"]["pollSecondsParameter"] = "confirmationSeconds"
    else:
        card["pipeline"]["confirmation"] = {"secondsParameter": "confirmationSeconds"}
    with pytest.raises(ProfileError) as error:
        validate_card(card, profile)
    assert error.value.code == "invalid_card"
