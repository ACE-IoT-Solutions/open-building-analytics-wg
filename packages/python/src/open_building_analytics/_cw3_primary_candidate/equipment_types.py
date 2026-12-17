"""Private exact original16b site_model equipment normalization, not ID inference.

Witness site_model.py118–183; called at the original runner phase. Adapter input
stamps and normalized result/context are deliberately separate source quantities.
"""

ALIASES = {
    "AHU": "AHU",
    "AIRHANDLINGUNIT": "AHU",
    "AIR-HANDLING-UNIT": "AHU",
    "RTU": "AHU",
    "ROOFTOP": "AHU",
    "ROOFTOPUNIT": "AHU",
    "MAU": "AHU",
    "DOAS": "AHU",
    "CV": "AHU",
    "CV_AHU": "AHU",
    "CVAHU": "AHU",
    "VAV_AHU": "AHU",
    "VAVAHU": "AHU",
    "UNITVENTILATOR": "AHU",
    "UV": "AHU",
    "ERV": "AHU",
    "VAV": "VAV",
    "VAVBOX": "VAV",
    "TERMINAL": "VAV",
    "CHW_PLANT": "CHW_PLANT",
    "CHWPLANT": "CHW_PLANT",
    "CHILLER": "CHW_PLANT",
    "CHW": "CHW_PLANT",
    "BOILER": "BOILER",
    "BOILERPLANT": "BOILER",
    "COOLING_TOWER": "COOLING_TOWER",
    "COOLINGTOWER": "COOLING_TOWER",
    "TOWER": "COOLING_TOWER",
    "CT": "COOLING_TOWER",
    "HP": "HP",
    "HEATPUMP": "HP",
    "HEAT_PUMP": "HP",
    "HEAT-PUMP": "HP",
    "VRF": "VRF",
    "VRV": "VRF",
    "WEATHER": "WEATHER",
    "METEO": "WEATHER",
    "METER": "METER",
    "FCU": "FCU",
    "FANCOIL": "FCU",
    "FAN-COIL": "FCU",
    "FANCOILUNIT": "FCU",
    "BASEBOARD": "BASEBOARD",
    "BASEBOARDHEAT": "BASEBOARD",
    "ZONE": "ZONE_OTHER",
    "ZONE_OTHER": "ZONE_OTHER",
    "GENERAL": "GENERAL",
    "UNKNOWN": "UNKNOWN",
}


def normalize(raw: str | None) -> str:
    if raw is None:
        return ""
    text = str(raw).strip()
    if not text:
        return ""
    key = "".join(character for character in text.upper() if character.isalnum())
    if key in ALIASES:
        return ALIASES[key]
    compact = {
        "".join(character for character in alias if character.isalnum()): value
        for alias, value in ALIASES.items()
    }
    if key in compact:
        return compact[key]
    return text.upper()
