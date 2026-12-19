"""Data-only original83 input mapping; never imports an upstream Dataset/adapter."""

import pandas as pd


def equipment_frame(canonical, equipment_id, literal_role_map):
    mapping = {
        **literal_role_map,
        "weather_service_air_temperature": "weather_service_air_temperature",
        "weather_service_air_dew_point_temperature": "weather_service_air_dew_point_temperature",
        "weather_service_air_wet_bulb_temperature": "weather_service_air_wet_bulb_temperature",
    }
    rows = [row for row in canonical["history"] if row["equipment_id"] == equipment_id]
    index = pd.DatetimeIndex(
        pd.to_datetime([row["ts"] for row in rows], unit="ms", utc=True), name="timestamp_utc"
    )
    columns = {}
    for column in canonical["history_columns"]:
        name = column["name"]
        values = pd.Series([row.get(name) for row in rows], index=index)
        columns[mapping.get(name, name)] = (
            pd.to_numeric(values, errors="coerce") if column["type"] != "text" else values
        )
    frame = pd.DataFrame(columns, index=index)
    frame = frame.sort_index(kind="stable")
    frame = frame[~frame.index.duplicated(keep="last")]
    frame = frame.loc[:, frame.notna().any()]
    frame.attrs["equipment_id"] = equipment_id
    if any(column["name"] == "operating_status" for column in canonical["history_columns"]):
        frame.attrs["run_proof_resolved"] = True
    declared = {
        mapping.get(row["sensor_role"], row["sensor_role"]): (
            row["window_start"] / 1000.0,
            row["window_end"] / 1000.0,
        )
        for row in canonical.get("sweep_series", [])
        if row["equipment_id"] == equipment_id
    }
    if declared:
        frame.attrs["sweep_series"] = declared
    units = {row["role"]: row["unit"] for row in canonical["authorized_series"]}
    frame.attrs["role_units"] = {
        mapping.get(key, key): value for key, value in units.items() if value
    }
    return frame


def weather_frame(canonical):
    rows = canonical["weather"]
    if not rows:
        return None
    index = pd.DatetimeIndex(pd.to_datetime([row["ts"] for row in rows], unit="ms", utc=True))
    frame = pd.DataFrame(
        {
            "weather_service_air_temperature": [
                row.get("weather_service_air_temperature") for row in rows
            ],
            "weather_service_air_dew_point_temperature": [
                row.get("weather_service_air_dew_point_temperature") for row in rows
            ],
        },
        index=index,
    )
    return frame[~frame.index.duplicated(keep="last")].sort_index()


def original83_arguments(rule_id, frame, weather, literal_parity_contract):
    # Exact old adapter: each3 rule's first allowed kind is vav, even when the
    # captured equipment name says AHU. This is a parity-only stamping policy.
    frame.attrs["equipment_type"] = "VAV"
    return dict(
        equipment_id=frame.attrs["equipment_id"],
        equipment_kind="vav",
        poll_seconds=300.0,
        params_by_rule={
            rule_id: {"confirm_min": literal_parity_contract["confirm_min"].get(rule_id, 0.0)}
        },
        weather_frame=None if weather is None else weather.copy(),
        require_operational_gates=True,
        apply_quality=False,
    )
