-- Effective weather columns are native latest-prior, MAX-duplicate, age<=1500s values.
CREATE TEMP TABLE ec_raw AS
SELECT row_id, tick, proof_active,
       CASE WHEN NOT assessed THEN FALSE
            WHEN weather_service_air_temperature >= p.dry_bulb_low
                 AND weather_service_air_temperature < p.dry_bulb_high
                 AND weather_service_air_dew_point_temperature < p.dew_point_high
                 AND cooling_valve_position_command > p.cooling_open
                 AND outdoor_air_intake_damper_position_command < p.damper_high THEN TRUE
            ELSE FALSE END AS raw_fault,
       FALSE AS range_error
FROM ec_ready CROSS JOIN ec_parameters p;
