"""Availability-first raw FCU transport; educational screening, not commissioned controls."""

from typing import NoReturn

from ..cards import describe

TRANSPORT = "oba-unitary-fcu-json-v1"
POLICY = "oba-g36-fcu-sz-60s-v1"
IMPLEMENTATION = "packages/python/src/open_building_analytics/unitary_fcu/public.py"
IDS = tuple(f"g36.fcu.fc{i:02}" for i in range(1, 6))


class UnitaryFCUError(ValueError):
    """Stable full native refusal envelope."""

    def __init__(self, response: dict):
        self.response = response
        self.code = response["error"]["code"]
        self.path = response["error"]["path"]
        super().__init__(response["error"]["message"])

    def envelope(self) -> dict:
        return self.response


def refuse(selected, code, path, message) -> NoReturn:
    raise UnitaryFCUError(
        dict(
            transportId=TRANSPORT,
            policyId=POLICY,
            ruleId=selected,
            error=dict(code=code, path=path, message=message),
        )
    )


def evaluate_unitary_fcu(canonical_id: str, raw_json: str) -> dict:
    """Resolve catalog capability before touching payload, kernel or runtime schemas."""
    selected = canonical_id if type(canonical_id) is str and canonical_id in IDS else None
    if selected is None:
        refuse(None, "unknown_rule", "/ruleId", "Unknown FCU rule.")
    assert selected is not None
    try:
        card = describe(selected)
    except KeyError:
        card = {}
    capability = card.get("implementations", {}).get("python", {})
    if not isinstance(capability, dict) or capability.get("status") not in {
        "implemented",
        "verified",
    }:
        refuse(selected, "not_implemented", "/ruleId", "Native FCU implementation is unavailable.")
    expected = dict(
        policyId=POLICY,
        family="fcu",
        condition=IDS.index(selected) + 1,
        classifierId="oba-g36-fcu-state-v1",
    )
    unitary = card.get("pipeline", {}).get("unitary")
    if (
        not isinstance(unitary, dict)
        or type(unitary.get("condition")) is not int
        or unitary.get("condition") != expected["condition"]
        or card.get("id") != selected
        or card.get("family") != "g36.fcu"
        or card.get("pipeline", {}).get("unitary") != expected
        or capability.get("path") != IMPLEMENTATION
    ):
        refuse(selected, "invalid_configuration", "/card", "Native card binding is inconsistent.")
    from .private import evaluate_request as candidate

    response = candidate(selected, raw_json)
    if "error" in response:
        raise UnitaryFCUError(response)
    return response


def evaluate_request(canonical_id: str, raw_json: str) -> dict:
    """Return either a full success envelope or the stable native error envelope."""
    try:
        return evaluate_unitary_fcu(canonical_id, raw_json)
    except UnitaryFCUError as error:
        return error.envelope()
