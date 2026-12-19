"""Frozen literal properties only; no production formatter supplies expected data."""

ANNOTATIONS = {
    "defaultNaNBits",
    "candidateStatus",
    "candidateBoundary",
    "grammar",
    "runtimeOutcome",
}


def equal(a, b):
    if type(a) is not type(b):
        return False
    if type(a) is list:
        return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
    if type(a) is dict:
        return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    return a == b


def compare(spec, observed):
    errors = []
    for key, wanted in spec["expected"].items():
        if key in ANNOTATIONS:
            continue
        if key not in observed:
            errors.append({"field": key, "error": "missing actual property"})
        elif not equal(wanted, observed[key]):
            errors.append({"field": key, "expected": wanted, "actual": observed[key]})
    return errors
