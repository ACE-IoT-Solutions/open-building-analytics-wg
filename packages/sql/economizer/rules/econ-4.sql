-- Source operation order: selected separation → numerator → denominator → ratio → percent.
-- A NULL comparison threshold does NOT make selected ratio arithmetic unreachable.
CREATE TEMP TABLE ec_separation AS
SELECT h.*, CASE WHEN assessed AND mixed_air_temperature IS NOT NULL
                          AND return_air_temperature IS NOT NULL
                          AND outdoor_air_intake_temperature IS NOT NULL
                 THEN TRUE ELSE FALSE END AS temperatures_ready,
       CASE WHEN assessed AND mixed_air_temperature IS NOT NULL
                          AND return_air_temperature IS NOT NULL
                          AND outdoor_air_intake_temperature IS NOT NULL
            THEN oba_fcu_primitive.op_sub(return_air_temperature, outdoor_air_intake_temperature)
            ELSE NULL END AS separation,
       CASE WHEN outdoor_air_intake_minimum IS NULL
                      OR outdoor_air_intake_minimum < 0
                      OR outdoor_air_intake_minimum > 100 THEN p.default_oa
            WHEN outdoor_air_intake_minimum = 0 THEN NULL
            ELSE greatest(outdoor_air_intake_minimum - p.oa_margin, 0) END AS oa_threshold
FROM ec_ready h CROSS JOIN ec_parameters p;
CREATE TEMP TABLE ec_numerator AS
SELECT h.*, CASE WHEN temperatures_ready AND oba_fcu_primitive.finite_value(separation)
                          AND abs(separation) > p.separation_min THEN TRUE ELSE FALSE END AS ratio_reached,
       CASE WHEN temperatures_ready AND oba_fcu_primitive.finite_value(separation)
                          AND abs(separation) > p.separation_min
            THEN oba_fcu_primitive.op_sub(mixed_air_temperature, return_air_temperature)
            ELSE NULL END AS numerator
FROM ec_separation h CROSS JOIN ec_parameters p;
CREATE TEMP TABLE ec_denominator AS
SELECT h.*, CASE WHEN ratio_reached AND oba_fcu_primitive.finite_value(numerator)
                THEN oba_fcu_primitive.op_sub(outdoor_air_intake_temperature, return_air_temperature)
                ELSE NULL END AS denominator
FROM ec_numerator h;
CREATE TEMP TABLE ec_ratio AS
SELECT h.*, CASE WHEN ratio_reached AND oba_fcu_primitive.finite_value(numerator)
                          AND oba_fcu_primitive.finite_value(denominator) AND denominator <> 0
                THEN oba_fcu_primitive.op_div(numerator, denominator) ELSE NULL END AS ratio
FROM ec_denominator h;
CREATE TEMP TABLE ec_percent AS
SELECT h.*, CASE WHEN ratio_reached AND oba_fcu_primitive.finite_value(ratio)
                THEN oba_fcu_primitive.op_mul(ratio, 100) ELSE NULL END AS percent_oa
FROM ec_ratio h;
CREATE TEMP TABLE ec_arithmetic AS
SELECT *, CASE WHEN temperatures_ready AND NOT oba_fcu_primitive.finite_value(separation) THEN TRUE
               WHEN NOT ratio_reached THEN FALSE
               WHEN NOT oba_fcu_primitive.finite_value(numerator) THEN TRUE
               WHEN NOT oba_fcu_primitive.finite_value(denominator) THEN TRUE
               WHEN denominator = 0 THEN FALSE
               WHEN NOT oba_fcu_primitive.finite_value(ratio) THEN TRUE
               WHEN ratio = 0 AND numerator <> 0 THEN TRUE
               WHEN NOT oba_fcu_primitive.finite_value(percent_oa) THEN TRUE
               ELSE FALSE END AS range_error
FROM ec_percent;
CREATE TEMP TABLE ec_raw AS
SELECT row_id, tick, proof_active,
       CASE WHEN ratio_reached AND NOT range_error AND percent_oa < oa_threshold
            THEN TRUE ELSE FALSE END AS raw_fault, range_error
FROM ec_arithmetic;
