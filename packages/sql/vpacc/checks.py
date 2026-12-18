"""Closed owned-metadata checks with deterministic pointer and no user coercion."""

from .errors import Refusal, pointer
from .values import plain_object


def object_at(value, code, path):
    if not plain_object(value):
        raise Refusal(code, path)
    return value


def extras(value, allowed, code, path):
    unknown = sorted(set(value) - set(allowed))
    if unknown:
        raise Refusal(code, pointer(path, unknown[0]))


def field(value, key, test, code, path):
    if key not in value or not test(value[key]):
        raise Refusal(code, pointer(path, key))
    return value[key]


def literal(value, expected):
    return type(value) is str and value == expected
