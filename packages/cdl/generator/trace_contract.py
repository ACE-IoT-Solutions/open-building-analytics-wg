"""Identity alignment for verification-only traces; no diagnostic arithmetic."""


def identities(rows):
    if not isinstance(rows, list):
        raise ValueError("Trace rows must be an array")
    result = []
    for row in rows:
        if not isinstance(row, dict) or any(
            not isinstance(row.get(k), str) or not row[k] for k in ["ruleId", "caseId"]
        ):
            raise ValueError("Malformed trace identity")
        result.append((row["ruleId"], row["caseId"]))
    if len(set(result)) != len(result):
        raise ValueError("Duplicate trace identity")
    return set(result)


def aligned(bundle, generated, native):
    expected = identities(bundle)
    if not expected:
        raise ValueError("An empty bundle establishes no trace parity")
    if identities(generated) != expected or identities(native) != expected:
        raise ValueError("Both traces must contain every requested identity exactly once")
