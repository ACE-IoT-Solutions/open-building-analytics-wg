"""Validate explicit G36 state bindings without inferring site configuration."""

import math
from dataclasses import dataclass
from typing import Any


def pointer(value: str) -> str:
    """Escape one JSON Pointer component."""
    return value.replace("~", "~0").replace("/", "~1")


class BindingError(ValueError):
    """Stable structural error; human-readable messages are not the contract."""

    def __init__(self, code: str, path: str):
        self.code, self.path = code, path
        super().__init__(f"{code}: {path}")


@dataclass(frozen=True)
class Proof:
    source: str
    column: str
    threshold: float


@dataclass(frozen=True)
class Endpoint:
    column: str | None = None
    constant: float | None = None


@dataclass(frozen=True)
class Binding:
    mode: str
    proof: Proof
    state_column: str | None = None
    topology: str | None = None
    heating_column: str | None = None
    cooling_column: str | None = None
    damper_column: str | None = None
    endpoint: Endpoint | None = None

    def columns(self) -> set[str]:
        """All explicitly bound columns, including those needed only while running."""
        return {
            name
            for name in (
                self.proof.column,
                self.state_column,
                self.heating_column,
                self.cooling_column,
                self.damper_column,
                self.endpoint.column if self.endpoint else None,
            )
            if name is not None
        }


class _Validator:
    def __init__(self):
        self.errors: set[str] = set()

    def object(self, value: Any, path: str) -> dict[str, Any]:
        if not isinstance(value, dict):
            self.errors.add(path)
            return {}
        if any(not isinstance(key, str) for key in value):
            self.errors.add(path)
        return value

    def keys(self, value: dict, allowed: set[str], required: set[str], path: str):
        for key in set(value) - allowed | required - set(value):
            self.errors.add(f"{path}/{pointer(str(key))}")

    def string(self, value: Any, path: str) -> str:
        if not isinstance(value, str) or not value:
            self.errors.add(path)
            return ""
        return value

    def number(self, value: Any, path: str, percent: bool = False) -> float:
        valid = isinstance(value, (int, float)) and not isinstance(value, bool)
        try:
            result = float(value) if valid else float("nan")
        except OverflowError:
            result = float("nan")
        if not math.isfinite(result) or (percent and not 0 <= result <= 100):
            self.errors.add(path)
        return result

    def proof(self, value: Any) -> Proof:
        path = "/fanProof"
        item = self.object(value, path)
        names = {"source", "column", "threshold"}
        self.keys(item, names, names, path)
        source = item.get("source")
        if source not in ("status", "command"):
            self.errors.add(f"{path}/source")
        column = self.string(item.get("column"), f"{path}/column")
        threshold = self.number(item.get("threshold"), f"{path}/threshold", source == "command")
        return Proof(str(source), column, threshold)

    def coil(self, value: Any, path: str) -> str | None:
        item = self.object(value, path)
        self.keys(item, {"installed", "commandColumn"}, {"installed"}, path)
        installed = item.get("installed")
        if installed is False:
            if "commandColumn" in item:
                self.errors.add(f"{path}/commandColumn")
            return None
        if installed is not True:
            self.errors.add(f"{path}/installed")
            return None
        return self.string(item.get("commandColumn"), f"{path}/commandColumn")

    def endpoint(self, value: Any, path: str) -> Endpoint:
        item = self.object(value, path)
        if set(item) == {"constantPercent"}:
            return Endpoint(
                constant=self.number(item["constantPercent"], f"{path}/constantPercent", True)
            )
        if set(item) == {"column"}:
            return Endpoint(column=self.string(item["column"], f"{path}/column"))
        self.errors.add(path)
        return Endpoint()


def parse_binding(value: Any) -> Binding:
    """Compile a binding or raise the first structural JSON Pointer error."""
    validator = _Validator()
    item = validator.object(value, "")
    common = {"contractVersion", "mode", "fanProof"}
    derived = {"topology", "heatingCoil", "coolingCoil", "damperColumn"}
    endpoints = {"maxReturnAirPosition", "minimumOutdoorAirPosition"}
    mode, topology = item.get("mode"), item.get("topology")
    if mode == "supplied":
        allowed, required = common | {"stateColumn"}, common | {"stateColumn"}
    elif mode == "derived":
        selected = (
            {
                "return_fan": {"maxReturnAirPosition"},
                "relief_common": {"minimumOutdoorAirPosition"},
                "relief_separate_minimum": set(),
            }.get(topology)
            if isinstance(topology, str)
            else None
        )
        allowed = common | derived | (endpoints if selected is None else selected)
        required = common | derived | (selected or set())
    else:
        allowed, required = common | derived | endpoints | {"stateColumn"}, common
        validator.errors.add("/mode")
    validator.keys(item, allowed, required, "")
    if item.get("contractVersion") != "g36-mzvav-state-1":
        validator.errors.add("/contractVersion")
    proof = validator.proof(item.get("fanProof"))
    state, heat, cool, damper, endpoint = None, None, None, None, None
    if mode == "supplied":
        state = validator.string(item.get("stateColumn"), "/stateColumn")
    if mode == "derived":
        if topology not in ("return_fan", "relief_common", "relief_separate_minimum"):
            validator.errors.add("/topology")
        heat = validator.coil(item.get("heatingCoil"), "/heatingCoil")
        cool = validator.coil(item.get("coolingCoil"), "/coolingCoil")
        damper = validator.string(item.get("damperColumn"), "/damperColumn")
        if topology == "return_fan":
            endpoint = validator.endpoint(item.get("maxReturnAirPosition"), "/maxReturnAirPosition")
        elif topology == "relief_common":
            endpoint = validator.endpoint(
                item.get("minimumOutdoorAirPosition"), "/minimumOutdoorAirPosition"
            )
    if validator.errors:
        raise BindingError("invalid_configuration", min(validator.errors))
    return Binding(str(mode), proof, state, topology, heat, cool, damper, endpoint)
