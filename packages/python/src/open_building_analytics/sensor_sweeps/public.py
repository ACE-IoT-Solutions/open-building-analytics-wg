"""Fail-closed draft facade. No canonical sensor admission is currently present.

Metadata identity and actual capability are checked before caller data access.
A positive scientific-card witness must be installed by the later reviewed
admission step; an implemented label alone cannot enable this draft kernel.
"""

from .admission import preflight
from .contracts import POLICY, SweepError


def failure(profile_id: object, error: SweepError) -> dict:
    return dict(
        profileId=(
            profile_id
            if type(profile_id) is str and not any(0xD800 <= ord(c) <= 0xDFFF for c in profile_id)
            else None
        ),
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


def encode_result_json(result: dict) -> str:
    """Encode with Source default JSON spelling without a host integer-format cap.

    Object-returning evaluation remains unchanged. This explicit writer accepts
    only the existing string-keyed JSON result domain; it adds no scientific
    outcome or alternate refusal mapping.
    """
    from .integers import json_text

    return json_text(result)
