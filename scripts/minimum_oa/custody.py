"""Peel only the exact reviewed additive OA schema; retain strict historical custody."""

from copy import deepcopy
import hashlib
import json

SCHEMA_BEFORE = "96f4220d9c35a1f2f3d193a2995542d3f42db552b6cd2538dcd331947a640192"
SCHEMA_PHASE1 = "0c416de2f4b6b288305644b3e095aa3fd6d783e438336dfb8607ea7b312497f3"
# Foreign operand closure only; the exact older preimage remains unchanged.
SCHEMA_OPERANDS = "5e31b43a5b9cdf7f74bebf884e8e7af8cd92227f37c85e42e5c85cffa517d965"


def canonical_sha(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()


def before_minimum_oa(document):
    """Unknown mutations remain untouched and fail older custody checks."""
    from scripts.vpacc_r_custody import before_vpacc_r

    from scripts.chilled_water.custody import before_chilled_water

    result = before_vpacc_r(before_chilled_water(deepcopy(document)))
    if canonical_sha(result) not in {SCHEMA_PHASE1, SCHEMA_OPERANDS}:
        return result
    for language in result["properties"]["implementations"]["properties"].values():
        profiles = language["properties"]["profiles"]
        profiles["additionalProperties"] = profiles["additionalProperties"]["oneOf"][0]
    result["properties"]["pipeline"]["oneOf"] = result["properties"]["pipeline"]["oneOf"][:-1]
    result["properties"]["outputs"]["oneOf"] = result["properties"]["outputs"]["oneOf"][:-1]
    result["allOf"] = result["allOf"][:-3]
    result["allOf"][0] = result["allOf"][0]["else"]
    if canonical_sha(result) != SCHEMA_BEFORE:
        raise ValueError("OA metadata altered an older schema branch")
    return result
