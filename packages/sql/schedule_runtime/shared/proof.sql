-- Per-row priority differs between MOTOR and247. A nonnull OFF defeats a later ON.
CREATE TEMP VIEW sr_row_proof AS
SELECT row_no,
       COALESCE(
           supply_fan_operating_status > 0.05,
           pump_operating_status > 0.05,
           chilled_water_pump_operating_status > 0.05,
           chiller_operating_status > 0.05,
           compressor_operating_status > 0.05,
           supply_fan_command > 0.05,
           chilled_water_pump_command > 0.5,
           condenser_water_pump_command > 0.5,
           cooling_tower_fan_command > 0.5
       ) AS motor_on,
       COALESCE(
           supply_fan_operating_status > 0.05,
           pump_operating_status > 0.05,
           chilled_water_pump_operating_status > 0.05,
           chiller_operating_status > 0.05,
           compressor_operating_status > 0.05,
           chiller_electric_current > 0.05,
           cooling_tower_fan_command > 0.5,
           supply_fan_command > 0.05,
           chilled_water_pump_command > 0.5
       ) AS always_on
FROM sr_history;
