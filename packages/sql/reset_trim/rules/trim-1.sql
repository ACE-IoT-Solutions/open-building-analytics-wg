-- Native portable TRIM predicate; all finite roles were admitted independently.
-- ABI rt_history contains partition_id,row_id,tick and the literal source role columns.
-- No integer coercion of fractional nonnegative request counts.
CREATE TEMP TABLE rt_raw AS
SELECT h.partition_id, h.row_id, h.tick,
       CASE WHEN p.require_run_proof >= 0.5 AND coalesce(h.operating_status, 0) <= 0.05 THEN 0
            WHEN h.supply_fan_operating_status IS NOT NULL
                 AND h.supply_fan_operating_status <= p.fan_on_min THEN 0
            WHEN h.supply_fan_operating_status IS NULL AND h.supply_fan_command IS NOT NULL
                 AND h.supply_fan_command <= p.fan_on_min THEN 0
            WHEN h.discharge_air_static_pressure IS NULL
                 OR h.discharge_air_static_pressure_reset_request_count IS NULL THEN 0
            WHEN h.discharge_air_static_pressure > p.duct_hi
                 AND h.discharge_air_static_pressure_reset_request_count <= p.request_lo THEN 1
            ELSE 0 END AS raw_fault,
       CASE WHEN p.require_run_proof < 0.5 THEN 1
            WHEN h.operating_status > 0.05 THEN 1 ELSE 0 END AS proof_active
FROM rt_history h CROSS JOIN rt_parameters p;
CREATE TEMP TABLE rt_suppression AS
SELECT h.partition_id,
       CASE WHEN p.require_run_proof >= 0.5 AND count(h.operating_status) = 0
            THEN 1 ELSE 0 END AS skipped
FROM rt_history h CROSS JOIN rt_parameters p
GROUP BY h.partition_id, p.require_run_proof;
