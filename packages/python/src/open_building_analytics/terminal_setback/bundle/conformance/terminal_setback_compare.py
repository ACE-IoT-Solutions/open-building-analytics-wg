"""Exact bounded Source16/typed comparison; no evaluator import or tolerance."""

import struct

NATIVE_RESULT = "open_building_analytics.terminal_setback.result.TerminalSetbackResult"
SOURCE_RESULT = "open_fdd.rules.base.RuleResult"


def strict(actual, expected, path=""):
    if type(actual) is not type(expected):
        raise AssertionError(path + ": primitive type differs")
    if type(actual) is float:
        if struct.pack(">d", actual) != struct.pack(">d", expected):
            raise AssertionError(path + ": binary64 bits differ")
    elif type(actual) is dict:
        if list(actual) != list(expected):
            raise AssertionError(path + ": mapping membership/order differs")
        for key in expected:
            strict(actual[key], expected[key], path + "/" + key)
    elif type(actual) is list:
        if len(actual) != len(expected):
            raise AssertionError(path + ": sequence length differs")
        for position, (left, right) in enumerate(zip(actual, expected, strict=True)):
            strict(left, right, path + "/" + str(position))
    elif actual != expected:
        raise AssertionError(path + ": value differs")


def compare(projection, expected, actual_class):
    if actual_class != NATIVE_RESULT:
        raise AssertionError("Actual native result class differs from the declared logical pair")
    strict(projection, expected, "/source16-and-typed")
