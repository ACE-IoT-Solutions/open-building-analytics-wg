-- Every observed local hour is retained, including hours with no accepted
-- unoccupied evidence. Repeated DST hours remain separate UTC-start buckets.
CREATE TEMP TABLE aircx_hourly_counts AS
SELECT d.day_ordinal,h.hour_tick,h.hour_label,
       SUM(CASE WHEN d.parent_state='eligible' AND NOT d.occupied THEN 1 ELSE 0 END) AS sample_count,
       SUM(CASE WHEN d.parent_state='eligible' AND NOT d.occupied AND d.proof_state='on'
                THEN 1 ELSE 0 END) AS on_count
FROM aircx_daily_schedule d JOIN aircx_hour_facts h ON h.row_ordinal=d.row_ordinal
GROUP BY d.day_ordinal,h.hour_tick,h.hour_label;
CREATE TEMP TABLE aircx_hourly_results AS
SELECT h.*,
       CASE WHEN h.sample_count>0 THEN oba_fcu_primitive.op_div(
           oba_fcu_primitive.op_mul(CAST(100 AS DOUBLE PRECISION),CAST(h.on_count AS DOUBLE PRECISION)),
           CAST(h.sample_count AS DOUBLE PRECISION)) ELSE CAST(NULL AS DOUBLE PRECISION) END
           AS percentage
FROM aircx_hourly_counts h;
