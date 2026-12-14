-- Original OBA interpretation, MIT. Provenance: rules/g36.mzvav/fc15/card.yaml.
-- Signed qualified AIR-reference difference; no absolute value, exact-port alias or temperature fallback.
CREATE TEMP VIEW fc15_inputs AS
SELECT c.*, a.mean AS minuend, b.mean AS subtrahend,
       ei.value AS entering_error, eo.value AS leaving_error, f.value AS included_fan,
       CAST(1.7976931348623157e308 AS DOUBLE PRECISION) AS max_finite
FROM stage_evaluation c
LEFT JOIN stage_means a ON a.row_index = c.row_index AND a.role = 'heating_coil_leaving_air_temperature_reference'
LEFT JOIN stage_means b ON b.row_index = c.row_index AND b.role = 'heating_coil_entering_air_temperature_reference'
CROSS JOIN stage_rule_parameters ei CROSS JOIN stage_rule_parameters eo CROSS JOIN stage_rule_parameters f
WHERE ei.name = 'enteringAirError' AND eo.name = 'leavingAirError' AND f.name = 'includedFanTemperatureRise';

CREATE TEMP VIEW fc15_residual AS
SELECT *, CASE WHEN NOT predicate_ready THEN NULL
               WHEN subtrahend < 0 THEN
                 CASE WHEN minuend > max_finite + subtrahend THEN NULL
                      ELSE minuend - subtrahend END
               ELSE CASE WHEN minuend < -max_finite + subtrahend THEN NULL
                         ELSE minuend - subtrahend END END AS residual
FROM fc15_inputs;

CREATE TEMP VIEW stage_predicates AS
SELECT *, CASE WHEN predicate_ready
               THEN residual >= SQRT(entering_error * entering_error + leaving_error * leaving_error) + included_fan
               ELSE CAST(NULL AS BOOLEAN) END AS raw
FROM fc15_residual;
