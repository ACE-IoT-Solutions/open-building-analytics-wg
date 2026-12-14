-- Original OBA interpretation, MIT. Provenance: rules/g36.mzvav/fc08/card.yaml.
-- Preserve literal (SATmean - fanRise) - MATmean; unrepresentable intermediates are unknown.
CREATE TEMP VIEW fc08_inputs AS
SELECT c.*, s.mean AS supply_mean, m.mean AS mixed_mean, rise.value AS fan_rise,
       es.value AS supply_error, em.value AS mixed_error,
       CAST(1.7976931348623157e308 AS DOUBLE PRECISION) AS max_finite
FROM stage_evaluation c
LEFT JOIN stage_means s ON s.row_index = c.row_index AND s.role = 'discharge_air_temperature'
LEFT JOIN stage_means m ON m.row_index = c.row_index AND m.role = 'mixed_air_temperature'
CROSS JOIN stage_rule_parameters es CROSS JOIN stage_rule_parameters em CROSS JOIN stage_rule_parameters rise
WHERE es.name = 'supplyAirError' AND em.name = 'mixedAirError' AND rise.name = 'supplyFanTemperatureRise';

CREATE TEMP VIEW fc08_corrected AS
SELECT *, CASE WHEN NOT predicate_ready THEN NULL
               WHEN supply_mean < -max_finite + fan_rise THEN NULL
               ELSE supply_mean - fan_rise END AS corrected_supply
FROM fc08_inputs;

CREATE TEMP VIEW fc08_residual AS
SELECT *, CASE WHEN mixed_mean < 0 THEN
                 CASE WHEN corrected_supply > max_finite + mixed_mean THEN NULL
                      ELSE corrected_supply - mixed_mean END
               ELSE CASE WHEN corrected_supply < -max_finite + mixed_mean THEN NULL
                         ELSE corrected_supply - mixed_mean END END AS residual
FROM fc08_corrected;

CREATE TEMP VIEW stage_predicates AS
SELECT *, CASE WHEN predicate_ready
               THEN ABS(residual) > SQRT(supply_error * supply_error + mixed_error * mixed_error)
               ELSE CAST(NULL AS BOOLEAN) END AS raw
FROM fc08_residual;
