-- aircx_parameter_inputs contains declared metadata/defaults, original override
-- binary64 values and literal kind flags. All physical-unit transforms are here.
CREATE TEMP TABLE aircx_parameter_inverse_first AS
SELECT p.*,
       CASE WHEN source_unit = '°F'
                 THEN oba_fcu_primitive.op_sub(nominal_default, CAST(32 AS DOUBLE PRECISION))
            WHEN source_unit = 'inH2O'
                 THEN oba_fcu_primitive.op_mul(nominal_default, CAST(249.08891 AS DOUBLE PRECISION))
            WHEN source_unit = 'psi'
                 THEN oba_fcu_primitive.op_mul(nominal_default, CAST(6894.757293168 AS DOUBLE PRECISION))
            ELSE nominal_default END AS inverse_first
FROM aircx_parameter_inputs p;

CREATE TEMP TABLE aircx_parameter_canonical AS
SELECT p.*,
       CASE WHEN explicit_override THEN override_value
            WHEN source_unit IN ('°F', '°F difference')
                 THEN oba_fcu_primitive.op_div(inverse_first, CAST(1.8 AS DOUBLE PRECISION))
            ELSE inverse_first END AS canonical_value
FROM aircx_parameter_inverse_first p;

CREATE TEMP TABLE aircx_parameter_domains AS
SELECT p.*,
       CASE WHEN NOT explicit_override THEN TRUE
            ELSE kind_valid AND oba_fcu_primitive.finite_value(canonical_value)
                 AND (bound_min IS NULL OR canonical_value >= bound_min)
                 AND (bound_max IS NULL OR canonical_value <= bound_max)
                 AND (exclusive_min IS NULL OR canonical_value > exclusive_min)
                 AND (NOT integral OR FLOOR(canonical_value) = canonical_value) END AS domain_valid
FROM aircx_parameter_canonical p;

CREATE TEMP TABLE aircx_parameter_forward_first AS
SELECT p.*,
       CASE WHEN NOT domain_valid THEN CAST(NULL AS DOUBLE PRECISION)
            WHEN source_unit IN ('°F', '°F difference')
                 THEN oba_fcu_primitive.op_mul(canonical_value, CAST(1.8 AS DOUBLE PRECISION))
            WHEN source_unit = 'inH2O'
                 THEN oba_fcu_primitive.op_div(canonical_value, CAST(249.08891 AS DOUBLE PRECISION))
            WHEN source_unit = 'psi'
                 THEN oba_fcu_primitive.op_div(canonical_value, CAST(6894.757293168 AS DOUBLE PRECISION))
            ELSE canonical_value END AS forward_first
FROM aircx_parameter_domains p;

CREATE TEMP TABLE aircx_parameter_wire AS
SELECT p.*,
       CASE WHEN NOT domain_valid OR (oba_fcu_primitive.finite_value(forward_first) IS NOT TRUE)
                 THEN CAST(NULL AS DOUBLE PRECISION)
            WHEN source_unit = '°F'
                 THEN oba_fcu_primitive.op_add(forward_first, CAST(32 AS DOUBLE PRECISION))
            ELSE forward_first END AS wire_value
FROM aircx_parameter_forward_first p;

CREATE TEMP TABLE aircx_parameter_errors AS
SELECT name,
       CASE WHEN NOT domain_valid THEN 'invalid_configuration'
            ELSE 'unrepresentable_static_value' END AS error_code
FROM aircx_parameter_wire
WHERE NOT domain_valid OR (oba_fcu_primitive.finite_value(wire_value) IS NOT TRUE)
UNION ALL
SELECT lower.name, 'invalid_configuration'
FROM aircx_parameter_wire lower
JOIN aircx_parameter_wire upper
    ON upper.name = 'maximum' || SUBSTRING(lower.name FROM 8)
WHERE SUBSTRING(lower.name FROM 1 FOR 7) = 'minimum'
      AND lower.domain_valid AND upper.domain_valid
      AND oba_fcu_primitive.finite_value(lower.wire_value)
      AND oba_fcu_primitive.finite_value(upper.wire_value)
      AND NOT (lower.wire_value < upper.wire_value)
UNION ALL
SELECT maximum.name, 'invalid_configuration'
FROM aircx_parameter_wire maximum
JOIN aircx_parameter_wire duration
    ON (maximum.name = 'mixingMaximumSpanSeconds' AND duration.name = 'mixingWindowSeconds')
    OR (maximum.name = 'maximumSpanSeconds' AND duration.name = 'analysisWindowSeconds')
WHERE maximum.domain_valid AND duration.domain_valid
      AND oba_fcu_primitive.finite_value(maximum.wire_value)
      AND oba_fcu_primitive.finite_value(duration.wire_value)
      AND NOT (maximum.wire_value > duration.wire_value);
