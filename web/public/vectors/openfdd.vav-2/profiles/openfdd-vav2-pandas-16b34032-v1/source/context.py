"""Actual Source context precedence and equipment-stamp normalization."""

ALIASES = {
    **dict.fromkeys(
        (
            "AHU",
            "AIRHANDLINGUNIT",
            "AIR-HANDLING-UNIT",
            "RTU",
            "ROOFTOP",
            "ROOFTOPUNIT",
            "MAU",
            "DOAS",
            "CV",
            "CV_AHU",
            "CVAHU",
            "VAV_AHU",
            "VAVAHU",
            "UNITVENTILATOR",
            "UV",
            "ERV",
        ),
        "AHU",
    ),
    **dict.fromkeys(("VAV", "VAVBOX", "TERMINAL"), "VAV"),
    **dict.fromkeys(("CHW_PLANT", "CHWPLANT", "CHILLER", "CHW"), "CHW_PLANT"),
    **dict.fromkeys(("BOILER", "BOILERPLANT"), "BOILER"),
    **dict.fromkeys(("COOLING_TOWER", "COOLINGTOWER", "TOWER", "CT"), "COOLING_TOWER"),
    **dict.fromkeys(("HP", "HEATPUMP", "HEAT_PUMP", "HEAT-PUMP"), "HP"),
    "VRF": "VRF",
    "VRV": "VRF",
    "WEATHER": "WEATHER",
    "METEO": "WEATHER",
    "METER": "METER",
    **dict.fromkeys(("FCU", "FANCOIL", "FAN-COIL", "FANCOILUNIT"), "FCU"),
    "BASEBOARD": "BASEBOARD",
    "BASEBOARDHEAT": "BASEBOARD",
    "ZONE": "ZONE_OTHER",
    "ZONE_OTHER": "ZONE_OTHER",
    "GENERAL": "GENERAL",
    "UNKNOWN": "UNKNOWN",
}


def normalize_equipment_type(raw):
    if raw is None:
        return ""
    spelling = str(raw).strip()
    if not spelling:
        return ""
    key = "".join(char for char in spelling.upper() if char.isalnum())
    if key in ALIASES:
        return ALIASES[key]
    compact = {
        "".join(char for char in alias if char.isalnum()): target
        for alias, target in ALIASES.items()
    }
    return compact[key] if key in compact else spelling.upper()


def identities(frame, equipment_type, site_id, building_id):
    stamp = equipment_type or str(
        frame.attrs.get("equipment_type") or frame.attrs.get("equipType") or ""
    )
    kind = normalize_equipment_type(stamp) or "UNKNOWN"
    source_site = str(frame.attrs.get("site_id", ""))
    source_building = str(frame.attrs.get("building_id", ""))
    str(
        frame.attrs.get("equipment_type", kind)
    )  # Source eagerly coerces its unused third context value.
    return dict(
        site_id=site_id or source_site,
        building_id=building_id or source_building,
        equipment_type=kind,
    )
