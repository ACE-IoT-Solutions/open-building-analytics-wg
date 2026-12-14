-- Original OBA interpretation, MIT. Provenance: rules/g36.mzvav/fc06/card.yaml.
-- CURRENT fraction operands and independently PROCESSED separation have distinct bindings.
CREATE TEMP VIEW fc06_inputs AS
SELECT c.*, m.value AS current_mixed, r.value AS current_return, o.value AS current_outdoor,
       f.value AS total_flow, n.value AS active_minimum, rm.mean AS mean_return, om.mean AS mean_outdoor,
       sep.value AS separation_allowance, err.value AS fraction_allowance,
       CAST(1.7976931348623157e308 AS DOUBLE PRECISION) AS max_finite
FROM stage_evaluation c
LEFT JOIN stage_observations m ON m.row_index = c.row_index AND m.role = 'mixed_air_temperature'
LEFT JOIN stage_observations r ON r.row_index = c.row_index AND r.role = 'return_air_temperature'
LEFT JOIN stage_observations o ON o.row_index = c.row_index AND o.role = 'outdoor_air_temperature_reference'
LEFT JOIN stage_observations f ON f.row_index = c.row_index AND f.role = 'air_handling_unit_total_air_volume_flow_rate'
LEFT JOIN stage_observations n ON n.row_index = c.row_index AND n.role = 'active_minimum_outdoor_air_volume_flow_rate_setpoint'
LEFT JOIN stage_means rm ON rm.row_index = c.row_index AND rm.role = 'return_air_temperature'
LEFT JOIN stage_means om ON om.row_index = c.row_index AND om.role = 'outdoor_air_temperature_reference'
CROSS JOIN stage_rule_parameters sep CROSS JOIN stage_rule_parameters err
WHERE sep.name = 'minimumTemperatureSeparation' AND err.name = 'outdoorAirFractionError';

-- Guard subtraction overflow without rejecting finite ratios or inventing an epsilon floor.
CREATE TEMP VIEW fc06_differences AS
SELECT *,
       CASE WHEN NOT predicate_ready THEN NULL
            WHEN current_return < 0 THEN CASE WHEN current_mixed > max_finite + current_return THEN NULL ELSE current_mixed - current_return END
            ELSE CASE WHEN current_mixed < -max_finite + current_return THEN NULL ELSE current_mixed - current_return END END AS numerator,
       CASE WHEN NOT predicate_ready THEN NULL
            WHEN current_return < 0 THEN CASE WHEN current_outdoor > max_finite + current_return THEN NULL ELSE current_outdoor - current_return END
            ELSE CASE WHEN current_outdoor < -max_finite + current_return THEN NULL ELSE current_outdoor - current_return END END AS denominator,
       CASE WHEN NOT predicate_ready THEN NULL
            WHEN mean_outdoor < 0 THEN CASE WHEN mean_return > max_finite + mean_outdoor THEN NULL ELSE ABS(mean_return - mean_outdoor) END
            ELSE CASE WHEN mean_return < -max_finite + mean_outdoor THEN NULL ELSE ABS(mean_return - mean_outdoor) END END AS temperature_separation_k
FROM fc06_inputs;

CREATE TEMP VIEW fc06_ratios AS
SELECT *,
       CASE WHEN NOT predicate_ready OR denominator = 0 THEN NULL
            WHEN ABS(denominator) < 1 THEN
              CASE WHEN ABS(numerator) > max_finite * ABS(denominator) THEN NULL
                   ELSE numerator / NULLIF(denominator, 0) END
            ELSE numerator / NULLIF(denominator, 0) END AS estimated_ratio,
       CASE WHEN NOT predicate_ready OR total_flow <= 0 OR active_minimum < 0 THEN NULL
            WHEN total_flow < 1 THEN
              CASE WHEN active_minimum > max_finite * total_flow THEN NULL
                   ELSE active_minimum / NULLIF(total_flow, 0) END
            ELSE active_minimum / NULLIF(total_flow, 0) END AS minimum_ratio
FROM fc06_differences;

CREATE TEMP VIEW fc06_fractions AS
SELECT *, CASE WHEN ABS(estimated_ratio) > max_finite / 100 THEN NULL
               ELSE 100 * estimated_ratio END AS estimated_outdoor_air_fraction,
       CASE WHEN ABS(minimum_ratio) > max_finite / 100 THEN NULL
               ELSE 100 * minimum_ratio END AS minimum_outdoor_air_fraction
FROM fc06_ratios;

CREATE TEMP VIEW fc06_mismatch AS
SELECT *, CASE WHEN estimated_outdoor_air_fraction < 0 THEN
                 CASE WHEN minimum_outdoor_air_fraction > max_finite + estimated_outdoor_air_fraction THEN NULL
                      ELSE ABS(estimated_outdoor_air_fraction - minimum_outdoor_air_fraction) END
               ELSE ABS(estimated_outdoor_air_fraction - minimum_outdoor_air_fraction) END AS fraction_mismatch
FROM fc06_fractions;

CREATE TEMP VIEW fc06_eligibility AS
SELECT *, CASE WHEN NOT predicate_ready THEN CAST(NULL AS BOOLEAN)
               WHEN current_outdoor = current_return OR total_flow <= 0 OR active_minimum < 0
                    OR temperature_separation_k < separation_allowance THEN FALSE
               WHEN temperature_separation_k IS NULL THEN CAST(NULL AS BOOLEAN)
               ELSE TRUE END AS eligible
FROM fc06_mismatch;

-- Eligibility false is unassessed, never healthy. Shared confirmation resets on null raw.
CREATE TEMP VIEW stage_predicates AS
SELECT *, CAST(CASE WHEN eligible IS TRUE THEN 1 WHEN eligible IS FALSE THEN 0 ELSE NULL END AS DOUBLE PRECISION) AS input_eligibility,
       CASE WHEN eligible IS TRUE
            THEN fraction_mismatch > fraction_allowance
            ELSE CAST(NULL AS BOOLEAN) END AS raw
FROM fc06_eligibility;
