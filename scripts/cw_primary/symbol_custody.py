"""Keep procedural operands out of CW teaching symbols, with an exact historical inverse."""

from copy import deepcopy
import hashlib
import json

BEFORE = "b8837b7c5a720301000b1bdab70787e6451a4dadadb8ef5ccd5046b8fa50577a"
AFTER = "aa966d1f252f928b8c4243ee23ec6ca50e187ce0e7e4bcb40b817ce92bcd8e26"
FOREIGN_FIELDS = (
    "stage",
    "sourceOperand",
    "aparOperand",
    "vpaccOperand",
    "unitaryOperand",
    "aircxOperand",
    "economizerOperand",
)


def canonical(document):
    return hashlib.sha256(
        json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()


def proposed_schema(document):
    if canonical(document) != BEFORE:
        raise ValueError("CW symbol isolation requires the exact SQL3 schema")
    result = deepcopy(document)
    properties = result["allOf"][0]["then"]["properties"]
    if "math" in properties:
        raise ValueError("CW symbol preimage already has a math discriminator")
    properties["math"] = {
        "properties": {
            "symbols": {
                "items": {"not": {"anyOf": [{"required": [field]} for field in FOREIGN_FIELDS]}}
            }
        }
    }
    return result


def before_symbol_isolation(document):
    result = deepcopy(document)
    if canonical(result) != AFTER:
        return result
    del result["allOf"][0]["then"]["properties"]["math"]
    if canonical(result) != BEFORE or proposed_schema(result) != document:
        raise ValueError("CW symbol isolation changed another schema location")
    return result
