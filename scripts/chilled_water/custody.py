"""Exact additive0.6 schema projection; unknown edits stay visible to historical guards."""

from copy import deepcopy
from scripts.joint_schema_custody import before_joint_schema
from scripts.chilled_water.schema_migration import canonical

BEFORE = "85e3c8e92647e95f795272e216351ba4ab665ff1decc97d60d28c9a7bf1fd778"
AFTER = "3560a4ac97f00e68eece2d2b4e493d893250c6afe0c798a9bd781c4502369030"


def before_chilled_water(document):
    result = before_joint_schema(document)
    if canonical(result) != AFTER:
        return result
    result["properties"]["pipeline"]["oneOf"].pop()
    result["properties"]["outputs"]["oneOf"].pop()
    del result["allOf"][-2:]
    result["allOf"][0] = result["allOf"][0]["else"]
    if canonical(result) != BEFORE:
        raise ValueError("CHW migration altered an older schema branch")
    return result


def before_chilled_water_roles(document):
    """Only the exact nine-role suffix may precede older role proofs."""
    result = deepcopy(document)
    if canonical(result) != "debf6f5cf19adaccd7dd8bb8263160f7546d019454feebbb339db10913f0c49e":
        return result
    result["roles"] = result["roles"][:-9]
    if canonical(result) != "7a63fe4a550b04eaaff6df2db73c76a193bec0ab6f6becc8fb6025dcf2a5c8f8":
        raise ValueError("CHW migration altered older role records")
    return result
