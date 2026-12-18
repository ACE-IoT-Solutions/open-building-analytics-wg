"""Read-only role/unit/commissioning identities, never executable chart math."""

import json
from pathlib import Path

from .errors import Refusal

IDS = frozenset(("vpacc.airflow", "vpacc.zone-temperature", "vpacc.reheat-differential"))
FLAGS = {
    "vpacc.airflow": ("pressureIndependent",),
    "vpacc.zone-temperature": ("usableHeating",),
    "vpacc.reheat-differential": ("reheatInstalled", "dischargeSensorInstalled"),
}
FLAG_ORDER = ("pressureIndependent", "usableHeating", "reheatInstalled", "dischargeSensorInstalled")


def selected(rule_id):
    if type(rule_id) is not str or rule_id not in IDS:
        raise Refusal("unknown_rule", "/ruleId")


def definition(rule_id):
    # The public metadata/source gate runs before this trusted file is opened.
    registry = json.loads((Path(__file__).parent / "registry.json").read_bytes())
    for row in registry["channels"]:
        if row["channel"] == rule_id:
            return row
    raise Refusal("invalid_configuration", "/card/pipeline")
