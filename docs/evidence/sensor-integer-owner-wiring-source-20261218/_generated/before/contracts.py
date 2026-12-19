"""Prospective owned transport identity; canonical admission remains unavailable."""

from dataclasses import dataclass

POLICY = "openfdd-sensor-sweeps-16b34032-pandas-product-v1"
RULES = {
    "openfdd.sv-" + tail: "SV-" + tail.upper() for tail in ["range", "flatline", "spike", "stale"]
}
PROFILES = {key: "openfdd-" + value.lower() + "-pandas-16b34032-v1" for key, value in RULES.items()}
PATHS = {
    key: "packages/python/src/open_building_analytics/sensor_sweeps/sv_"
    + value.removeprefix("SV-").lower()
    + ".py"
    for key, value in RULES.items()
}


@dataclass
class SweepError(ValueError):
    code: str
    path: str
    message: str

    def __str__(self):
        return self.message


def pointer(parent: str, token: str) -> str:
    return parent + "/" + token.replace("~", "~0").replace("/", "~1")


def selection(rule_id: object) -> str:
    if type(rule_id) is not str or rule_id not in RULES:
        raise SweepError("unknown_rule", "/ruleId", "Unknown sensor sweep rule")
    return rule_id


def profile(rule_id: str, profile_id: object) -> None:
    if type(profile_id) is not str or profile_id != PROFILES[rule_id]:
        raise SweepError("unsupported_profile", "/profileId", "Unsupported sensor sweep profile")


class SourceCallRefusal(Exception):
    """Compatibility outcome of an explicit source-defined configuration conversion."""

    def __init__(self, source_error: Exception):
        self.source_error = source_error
        super().__init__(str(source_error))
