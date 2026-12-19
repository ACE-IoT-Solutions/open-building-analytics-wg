"""Unavailable source facade; unresolved owners never become caller refusals/healthy data."""


class NativeUtilityUnavailable(Exception):
    code = "not_implemented"
    path = "/ruleId"


def evaluate_utility_native(rule_id, *args, **kwargs):
    # No caller payload, profile descriptor or execution witness is consumed here.
    raise NativeUtilityUnavailable("Native SI utility policy and carrier owners are not admitted")
