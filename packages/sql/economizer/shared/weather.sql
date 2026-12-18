-- Per-variable reduction: discard NULL values BEFORE latest-time selection.
-- Weather tick order and duplicate timestamps are deliberately unrestricted.
CREATE TEMP TABLE ec_weather_temperature AS
SELECT tick, max(weather_service_air_temperature) AS value
FROM ec_weather WHERE weather_service_air_temperature IS NOT NULL GROUP BY tick;
CREATE TEMP TABLE ec_weather_dewpoint AS
SELECT tick, max(weather_service_air_dew_point_temperature) AS value
FROM ec_weather WHERE weather_service_air_dew_point_temperature IS NOT NULL GROUP BY tick;
CREATE TEMP TABLE ec_filled AS
SELECT h.row_id, h.tick, h.operating_status, h.supply_fan_operating_status,
       h.supply_fan_command, h.outdoor_air_intake_damper_position_command,
       h.outdoor_air_intake_temperature, h.return_air_temperature, h.mixed_air_temperature,
       h.cooling_valve_position_command, h.heating_valve_position_command,
       h.preheat_heating_coil_outlet_air_temperature,
       h.discharge_air_temperature_setpoint, h.outdoor_air_intake_minimum,
       coalesce(h.weather_service_air_temperature, (
           SELECT w.value FROM ec_weather_temperature w
           WHERE w.tick <= h.tick AND h.tick - w.tick <= 1500000000
           ORDER BY w.tick DESC LIMIT 1
       )) AS weather_service_air_temperature,
       coalesce(h.weather_service_air_dew_point_temperature, (
           SELECT w.value FROM ec_weather_dewpoint w
           WHERE w.tick <= h.tick AND h.tick - w.tick <= 1500000000
           ORDER BY w.tick DESC LIMIT 1
       )) AS weather_service_air_dew_point_temperature
FROM ec_history h;
