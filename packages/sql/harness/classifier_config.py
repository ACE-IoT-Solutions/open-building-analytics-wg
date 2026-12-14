"""Structural JSON binding validation; no per-row classifier decisions live here."""

import math
import re
from numbers import Real


def pointer(value: str) -> str:
    return value.replace("~", "~0").replace("/", "~1")


def finite(value):
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    try:
        number = float(value)
    except (ValueError, TypeError, OverflowError):
        return None
    return number if math.isfinite(number) else None


_DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def csv_number(value):
    """CSV lexemes are parsed explicitly; typed input never infers numbers from text."""
    if isinstance(value, str):
        value = value.strip()
        if _DECIMAL.fullmatch(value) is None:
            return None
        try:
            value = float(value)
        except (ValueError, OverflowError):
            return None
    return finite(value)


def validate(binding):
    """Return the first configuration JSON Pointer, or None for a valid binding."""
    errors = []

    def object_at(value, path, required, allowed):
        if not isinstance(value, dict):
            errors.append(path)
            return False
        errors.extend(path + "/" + pointer(key) for key in required - value.keys())
        errors.extend(path + "/" + pointer(key) for key in value.keys() - allowed)
        return True

    def column(value, path):
        if not isinstance(value, str) or not value:
            errors.append(path)

    def number(value, path, percent=False):
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            errors.append(path)
        elif finite(value) is None or (percent and not 0 <= value <= 100):
            errors.append(path)

    if not isinstance(binding, dict):
        return ""
    mode = binding.get("mode")
    common = {"contractVersion", "mode", "fanProof"}
    derived = {"topology", "heatingCoil", "coolingCoil", "damperColumn"}
    endpoint = {"return_fan": "maxReturnAirPosition", "relief_common": "minimumOutdoorAirPosition"}
    allowed = common | derived | {"stateColumn", *endpoint.values()}
    required = set(common)
    if mode == "supplied":
        allowed = required = common | {"stateColumn"}
    elif mode == "derived":
        required = common | derived
        allowed = set(required)
        topology = binding.get("topology")
        if isinstance(topology, str) and topology in endpoint:
            allowed.add(endpoint[topology])
            required.add(endpoint[topology])
        elif topology != "relief_separate_minimum":
            allowed |= set(endpoint.values())
    object_at(binding, "", required, allowed)
    if binding.get("contractVersion") != "g36-mzvav-state-1":
        errors.append("/contractVersion")
    if mode not in ("supplied", "derived"):
        errors.append("/mode")
    proof = binding.get("fanProof")
    if object_at(
        proof, "/fanProof", {"source", "column", "threshold"}, {"source", "column", "threshold"}
    ):
        assert isinstance(proof, dict)
        if proof.get("source") not in ("status", "command"):
            errors.append("/fanProof/source")
        column(proof.get("column"), "/fanProof/column")
        number(proof.get("threshold"), "/fanProof/threshold", proof.get("source") == "command")
    if mode == "supplied":
        column(binding.get("stateColumn"), "/stateColumn")
    elif mode == "derived":
        topology = binding.get("topology")
        if topology not in ("return_fan", "relief_common", "relief_separate_minimum"):
            errors.append("/topology")
        column(binding.get("damperColumn"), "/damperColumn")
        for name in ("heatingCoil", "coolingCoil"):
            coil = binding.get(name)
            installed = coil.get("installed") if isinstance(coil, dict) else None
            allowed = {"installed", "commandColumn"}
            required = {"installed"}
            if installed is True:
                required.add("commandColumn")
            elif installed is False:
                allowed.remove("commandColumn")
            if object_at(coil, "/" + name, required, allowed):
                assert isinstance(coil, dict)
                if not isinstance(installed, bool):
                    errors.append("/" + name + "/installed")
                if installed is True:
                    column(coil.get("commandColumn"), "/" + name + "/commandColumn")
        if isinstance(topology, str) and topology in endpoint:
            name = endpoint[topology]
            value = binding.get(name)
            if not isinstance(value, dict) or set(value) not in ({"constantPercent"}, {"column"}):
                errors.append("/" + name)
            elif "column" in value:
                column(value["column"], "/" + name + "/column")
            else:
                number(value["constantPercent"], "/" + name + "/constantPercent", True)
    return min(errors) if errors else None


def flatten(binding):
    """Translate validated binding fields into the one-row SQL config relation."""
    derived = binding["mode"] == "derived"
    heat = binding.get("heatingCoil", {"installed": False})
    cool = binding.get("coolingCoil", {"installed": False})
    endpoint = binding.get("maxReturnAirPosition", binding.get("minimumOutdoorAirPosition", {}))
    config = (
        binding["mode"],
        binding["fanProof"]["source"],
        binding["fanProof"]["column"],
        binding["fanProof"]["threshold"],
        binding.get("stateColumn"),
        binding.get("topology"),
        heat["installed"],
        heat.get("commandColumn"),
        cool["installed"],
        cool.get("commandColumn"),
        binding.get("damperColumn"),
        endpoint.get("column"),
        endpoint.get("constantPercent"),
    )
    columns = {binding["fanProof"]["column"]}
    if derived:
        columns.add(binding["damperColumn"])
        columns.update(coil["commandColumn"] for coil in (heat, cool) if coil["installed"])
        if "column" in endpoint:
            columns.add(endpoint["column"])
    else:
        columns.add(binding["stateColumn"])
    return config, columns
