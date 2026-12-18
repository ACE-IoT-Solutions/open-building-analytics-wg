-- source_totals(partition_id INTEGER, fault_us BIGINT/HUGEINT, covered_us, active_us,
--               skipped BOOLEAN), exact nonnegative sums. Empty input has no rows.
-- Scale6 for any positive held value, otherwise source CASE literal0.0 has scale1.
CREATE TEMP TABLE source_coefficients AS
SELECT *, CASE WHEN fault_us > 0 THEN 6 ELSE 1 END AS fault_scale,
          CASE WHEN covered_us > 0 THEN 6 ELSE 1 END AS covered_scale,
          CASE WHEN active_us > 0 THEN 6 ELSE 1 END AS active_scale
FROM source_totals;
CREATE TEMP TABLE source_summary AS
SELECT partition_id,
       CASE WHEN skipped THEN NULL
            ELSE sn_divide_text(fault_us, fault_scale, 36000, 1) END AS fault_hours,
       CASE WHEN skipped THEN '0.0'
            ELSE sn_divide_text(covered_us, covered_scale, 36000, 1) END AS covered_hours,
       CASE WHEN skipped THEN '0.0'
            ELSE sn_divide_text(active_us, active_scale, 36000, 1) END AS active_hours,
       CASE WHEN skipped THEN NULL WHEN active_us = 0 THEN '0.0'
            ELSE sn_divide_text(fault_us * 1000, fault_scale + 1,
                                active_us, active_scale) END AS fault_pct
FROM source_coefficients;
