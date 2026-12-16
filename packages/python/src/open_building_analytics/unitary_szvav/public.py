"""Availability-first raw SZVAV transport; educational screening, not commissioned controls."""

from typing import NoReturn

from ..cards import describe

TRANSPORT = "oba-unitary-szvav-json-v1"
POLICY = "oba-g36-fcu-sz-60s-v1"
IMPLEMENTATION = "packages/python/src/open_building_analytics/unitary_szvav/public.py"
IDS = tuple(f"g36.szvav.fc{i:02}" for i in range(2, 16))
PROFILE_BINDING = dict(
    schemaVersion="oba-profile-capability-v1",
    path=IMPLEMENTATION,
    policyId=POLICY,
    classifierId="oba-g36-sz-common-oa-state-v1",
    stateScope="derived-only-v1",
    authorityId="oba-szvav-native-hand-20261216-v2",
    membershipManifest=dict(
        path="spec/evaluation-profiles/szvav-derived-v1.json",
        sha256="0324b0ee5ed0e727e6a7ce7113796bb7adcf18c6aebde3f5a05a6a4886ebf8a5",
    ),
)


class UnitarySZVAVError(ValueError):
    """Stable full native refusal envelope."""

    def __init__(self, response: dict):
        self.response = response
        self.code = response["error"]["code"]
        self.path = response["error"]["path"]
        super().__init__(response["error"]["message"])

    def envelope(self) -> dict:
        return self.response


def refuse(selected, code, path, message) -> NoReturn:
    raise UnitarySZVAVError(
        dict(
            transportId=TRANSPORT,
            policyId=POLICY,
            ruleId=selected,
            error=dict(code=code, path=path, message=message),
        )
    )


def ensure_available(canonical_id: str) -> str:
    """Resolve this explicit profile before touching payload, kernel or runtime schemas."""
    selected = canonical_id if type(canonical_id) is str and canonical_id in IDS else None
    if selected is None:
        refuse(None, "unknown_rule", "/ruleId", "Unknown SZVAV rule.")
    assert selected is not None
    try:
        card = describe(selected)
    except KeyError:
        card = {}
    implementations = card.get("implementations")
    language = implementations.get("python") if type(implementations) is dict else None
    profiles = language.get("profiles") if type(language) is dict else None
    capability = profiles.get(TRANSPORT) if type(profiles) is dict else None
    if (
        not isinstance(capability, dict)
        or type(capability.get("status")) is not str
        or capability.get("status")
        not in {
            "implemented",
            "verified",
        }
    ):
        refuse(
            selected, "not_implemented", "/ruleId", "Native SZVAV implementation is unavailable."
        )
    assert isinstance(capability, dict)
    expected = dict(
        policyId=POLICY,
        family="szvav",
        condition=IDS.index(selected) + 2,
        classifierId="oba-g36-sz-common-oa-state-v1",
    )
    pipeline = card.get("pipeline")
    unitary = pipeline.get("unitary") if type(pipeline) is dict else None
    if (
        not isinstance(unitary, dict)
        or type(unitary.get("condition")) is not int
        or unitary.get("condition") != expected["condition"]
        or card.get("id") != selected
        or card.get("family") != "g36.szvav"
        or card.get("pipeline", {}).get("unitary") != expected
        or capability != dict(PROFILE_BINDING, status=capability["status"])
    ):
        refuse(selected, "invalid_configuration", "/card", "Native card binding is inconsistent.")
    return selected


def evaluate_unitary_szvav(canonical_id: str, raw_json: str) -> dict:
    """Evaluate derived-state educational screening after exact capability admission."""
    selected = ensure_available(canonical_id)
    from .private import evaluate_candidate as candidate

    response = candidate(selected, raw_json)
    if "error" in response:
        raise UnitarySZVAVError(response)
    return response


def evaluate_request(canonical_id: str, raw_json: str) -> dict:
    """Return either a full success envelope or the stable native error envelope."""
    try:
        return evaluate_unitary_szvav(canonical_id, raw_json)
    except UnitarySZVAVError as error:
        return error.envelope()
