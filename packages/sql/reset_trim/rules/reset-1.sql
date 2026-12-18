-- Native RESET operation stages. slope_double is the source NUMERIC ratio converted once.
-- Each table is an optimizer boundary; no reassociation of subtract/multiply/add/subtract.
CREATE TEMP TABLE rt_gate AS
WITH fan AS (
    SELECT h.*,
           CASE WHEN supply_fan_operating_status IS NOT NULL
                THEN CASE WHEN supply_fan_operating_status > p.fan_on_min THEN 1 ELSE 0 END
                WHEN supply_fan_command IS NOT NULL
                THEN CASE WHEN supply_fan_command > p.fan_on_min THEN 1 ELSE 0 END
                ELSE NULL END AS fan_on
    FROM rt_history h CROSS JOIN rt_parameters p
)
SELECT h.*,
       CASE WHEN p.require_run_proof >= 0.5 AND coalesce(h.operating_status, 0) <= 0.05
                 THEN FALSE
            WHEN coalesce(h.fan_on, 0) = 0 THEN FALSE
            WHEN h.discharge_air_temperature_setpoint IS NULL
                 OR h.outdoor_air_intake_temperature IS NULL THEN FALSE ELSE TRUE END AS assessed,
       CASE WHEN h.fan_on IS NULL THEN 0 WHEN p.require_run_proof < 0.5 THEN 1
            WHEN h.operating_status > 0.05 THEN 1 ELSE 0 END AS proof_active
FROM fan h CROSS JOIN rt_parameters p;
CREATE TEMP TABLE rt_deviation AS
SELECT h.*, CASE WHEN assessed THEN oba_fcu_primitive.op_sub(
    outdoor_air_intake_temperature, p.reset_oat_ref) ELSE NULL END AS deviation
FROM rt_gate h CROSS JOIN rt_parameters p;
CREATE TEMP TABLE rt_product AS
SELECT h.*, CASE WHEN assessed AND oba_fcu_primitive.finite_value(deviation)
                THEN oba_fcu_primitive.op_mul(p.slope_double, deviation) ELSE NULL END AS product
FROM rt_deviation h CROSS JOIN rt_parameters p;
CREATE TEMP TABLE rt_expected AS
SELECT h.*, CASE WHEN assessed AND oba_fcu_primitive.finite_value(product)
                THEN oba_fcu_primitive.op_add(p.reset_sat_at_ref, product) ELSE NULL END AS expected
FROM rt_product h CROSS JOIN rt_parameters p;
CREATE TEMP TABLE rt_error AS
SELECT h.*, CASE WHEN assessed AND oba_fcu_primitive.finite_value(expected)
                THEN oba_fcu_primitive.op_sub(discharge_air_temperature_setpoint, expected)
                ELSE NULL END AS signed_error
FROM rt_expected h;
CREATE TEMP TABLE rt_arithmetic AS
SELECT *, CASE WHEN NOT assessed THEN FALSE
               WHEN NOT oba_fcu_primitive.finite_value(deviation) THEN TRUE
               WHEN NOT oba_fcu_primitive.finite_value(product) THEN TRUE
               WHEN product = 0 AND deviation <> 0 THEN TRUE
               WHEN NOT oba_fcu_primitive.finite_value(expected) THEN TRUE
               WHEN NOT oba_fcu_primitive.finite_value(signed_error) THEN TRUE
               ELSE FALSE END AS range_error
FROM rt_error;
-- Engine must fetch/assert range_error on ALL rows before publishing any successful body.
CREATE TEMP TABLE rt_raw AS
SELECT h.partition_id, h.row_id, h.tick,
       CASE WHEN assessed AND NOT range_error AND abs(signed_error) > p.reset_err
            THEN 1 ELSE 0 END AS raw_fault, h.proof_active
FROM rt_arithmetic h CROSS JOIN rt_parameters p;
CREATE TEMP TABLE rt_suppression AS
SELECT h.partition_id,
       CASE WHEN (p.require_run_proof >= 0.5 AND count(h.operating_status) = 0)
                      OR count(h.supply_fan_operating_status) + count(h.supply_fan_command) = 0
            THEN 1 ELSE 0 END AS skipped
FROM rt_history h CROSS JOIN rt_parameters p
GROUP BY h.partition_id, p.require_run_proof;
