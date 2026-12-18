"""Fail-closed draft facade. No canonical sensor admission is currently present.

Metadata identity and actual capability are checked before caller data access.
A positive scientific-card witness must be installed by the later reviewed
admission step; an implemented label alone cannot enable this draft kernel.
"""

import hashlib
import json
from pathlib import Path

from .contracts import PATHS, POLICY, SweepError, profile, selection

ADMISSION = Path(__file__).with_name("_source") / "admission.json"


def preflight(rule_id: object, profile_id: object) -> str:
    selected = selection(rule_id)
    from ..cards import describe

    try:
        card = describe(selected)
    except KeyError as error:
        raise SweepError(
            "not_implemented", "/ruleId", "Native sensor sweep is not admitted"
        ) from error
    capability = card.get("implementations", {}).get("python", {})
    if (
        not isinstance(capability, dict)
        or type(capability.get("status")) is not str
        or capability.get("status")
        not in {
            "implemented",
            "verified",
        }
    ):
        raise SweepError("not_implemented", "/ruleId", "Native sensor sweep is not admitted")
    if capability.get("path") != PATHS[selected]:
        raise SweepError(
            "invalid_configuration",
            "/card/implementations/python/path",
            "Unexpected native source path",
        )
    if ADMISSION.is_symlink():
        raise SweepError(
            "invalid_configuration", "/card", "Admission witness aliases are forbidden"
        )
    witnesses = json.loads(ADMISSION.read_bytes())
    protected = {
        key: value for key, value in card.items() if key not in {"implementations", "revision"}
    }
    actual_hash = hashlib.sha256(
        json.dumps(protected, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()
    if witnesses.get(selected) != actual_hash:
        raise SweepError("invalid_configuration", "/card", "Unqualified sensor scientific metadata")
    profile(selected, profile_id)
    return selected


def failure(profile_id: object, error: SweepError) -> dict:
    return dict(
        profileId=profile_id if type(profile_id) is str else None,
        policyId=POLICY,
        error=dict(code=error.code, path=error.path, message=error.message),
    )


def evaluate_sensor_sweep_json(rule_id: object, profile_id: object, request) -> dict:
    try:
        selected = preflight(rule_id, profile_id)
        from .lexical import loads
        from .engine import evaluate_request

        return evaluate_request(selected, loads(request))
    except SweepError as error:
        return failure(profile_id, error)


def evaluate_sensor_sweep_csv(
    rule_id: object, profile_id: object, csv_bytes, configuration
) -> dict:
    try:
        selected = preflight(rule_id, profile_id)
        from .lexical import loads
        from .validation import csv_configuration
        from .csv_codec import assemble
        from .engine import evaluate_request

        checked = csv_configuration(selected, loads(configuration))
        request = assemble(csv_bytes, checked)
        return evaluate_request(selected, request)
    except SweepError as error:
        return failure(profile_id, error)
