CREATE TEMP TABLE ec_raw AS
SELECT row_id, tick, proof_active,
       CASE WHEN NOT assessed THEN FALSE
            WHEN weather_service_air_temperature < p.dry_bulb_low
                 AND outdoor_air_intake_damper_position_command > p.damper_high THEN TRUE
            ELSE FALSE END AS raw_fault,
       FALSE AS range_error
FROM ec_ready CROSS JOIN ec_parameters p;
