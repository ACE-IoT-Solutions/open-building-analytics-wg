"""Authenticate the owned terminal wrapper before historical schema custody checks."""

from copy import deepcopy
import hashlib
import json

AFTER = "4377bd3b83c07b240e3f632db27d06968096370472e478e59ce766a7626b6ead"
BEFORE = "2be77a9b593243eb8125e8904fc4d0a0d40a3a95129563a6d51cf45115f0938e"
SELECTOR = {"required": ["id"], "properties": {"id": {"const": "openfdd.vav-2"}}}
FIELDS = {"pipeline", "outputs", "parameters", "implementations"}


def before_terminal_setback_schema(document):
    """Peel one exact reviewed postimage; never hide owned or foreign mutations."""
    canonical = json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    if hashlib.sha256(canonical.encode()).hexdigest() != AFTER:
        branches = document.get("allOf", [])
        if len(branches) == 1 and {"if", "then", "else"} <= set(branches[0]):
            raise ValueError("Terminal setback schema postimage changed")
        return document
    result = deepcopy(document)
    wrapper = result["allOf"][0]
    if len(result["allOf"]) != 1 or wrapper["if"] != SELECTOR:
        raise ValueError("Terminal setback schema selector changed")
    foreign = wrapper["else"]
    if set(foreign) != {"properties", "allOf"} or set(foreign["properties"]) != FIELDS:
        raise ValueError("Terminal setback foreign schema shape changed")
    result["properties"].update(foreign["properties"])
    result["allOf"] = foreign["allOf"]
    restored = (json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode()
    if hashlib.sha256(restored).hexdigest() != BEFORE:
        raise ValueError("Terminal setback schema changed preserved foreign bytes")
    return result
