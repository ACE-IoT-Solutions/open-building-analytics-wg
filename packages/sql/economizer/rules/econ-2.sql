-- ec_ready.assessed for ECON-2 is ONLY the optional resolved proof gate.
-- No own-fan/startup gate or percent-to-fraction conversion belongs to this rule.
CREATE TEMP TABLE ec_raw AS
SELECT row_id, tick, proof_active,
       CASE WHEN NOT assessed THEN FALSE
            WHEN outdoor_air_intake_temperature > p.oat_high
                 AND outdoor_air_intake_damper_position_command > p.damper_high THEN TRUE
            ELSE FALSE END AS raw_fault,
       FALSE AS range_error
FROM ec_ready CROSS JOIN ec_parameters p;
