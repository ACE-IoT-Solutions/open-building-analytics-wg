-- ec_ready.assessed owns proof→fan→startup in source order; no measurement validity gate.
CREATE TEMP TABLE ec_raw AS
SELECT row_id, tick, proof_active,
       CASE WHEN NOT assessed THEN FALSE
            WHEN outdoor_air_intake_damper_position_command < p.damper_low
                 AND outdoor_air_intake_temperature > p.oat_high THEN TRUE
            ELSE FALSE END AS raw_fault,
       FALSE AS range_error
FROM ec_ready CROSS JOIN ec_parameters p;
