-- Original OBA interpretation, MIT. Provenance: rules/g36.mzvav/fc10/card.yaml.
-- Preserve the literal MATmean - OATmean; unavailable residuals are never infinity faults.
CREATE TEMP VIEW fc10_inputs AS
SELECT c.*, m.mean AS mixed_mean, o.mean AS outdoor_mean,
       em.value AS mixed_error, eo.value AS outdoor_error,
       CAST(1.7976931348623157e308 AS DOUBLE PRECISION) AS max_finite
FROM stage_evaluation c
LEFT JOIN stage_means m ON m.row_index = c.row_index AND m.role = 'mixed_air_temperature'
LEFT JOIN stage_means o ON o.row_index = c.row_index AND o.role = 'outdoor_air_temperature_reference'
CROSS JOIN stage_rule_parameters em CROSS JOIN stage_rule_parameters eo
WHERE em.name = 'mixedAirError' AND eo.name = 'outdoorAirError';

CREATE TEMP VIEW fc10_residual AS
SELECT *, CASE WHEN NOT predicate_ready THEN NULL
               WHEN outdoor_mean < 0 THEN
                 CASE WHEN mixed_mean > max_finite + outdoor_mean THEN NULL
                      ELSE mixed_mean - outdoor_mean END
               ELSE CASE WHEN mixed_mean < -max_finite + outdoor_mean THEN NULL
                         ELSE mixed_mean - outdoor_mean END END AS residual
FROM fc10_inputs;

CREATE TEMP VIEW stage_predicates AS
SELECT *, CASE WHEN predicate_ready
               THEN ABS(residual) > SQRT(mixed_error * mixed_error + outdoor_error * outdoor_error)
               ELSE CAST(NULL AS BOOLEAN) END AS raw
FROM fc10_residual;
