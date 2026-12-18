-- Date exceptions replace the weekly list even when that exception is empty.
CREATE TEMP TABLE aircx_daily_schedule AS
SELECT d.*,
       CASE WHEN EXISTS(SELECT 1 FROM aircx_schedule_exception_dates e
                        WHERE e.date_label=CAST(d.local_date AS TEXT)) THEN
                 EXISTS(SELECT 1 FROM aircx_schedule_exceptions e
                        WHERE e.date_label=CAST(d.local_date AS TEXT)
                          AND e.start_minute <= d.local_minute AND d.local_minute < e.end_minute)
            ELSE EXISTS(SELECT 1 FROM aircx_schedule_weekly w
                        WHERE w.weekday=d.weekday_monday_zero
                          AND w.start_minute <= d.local_minute AND d.local_minute < w.end_minute)
            END AS occupied
FROM aircx_daily_rows d;
CREATE TEMP TABLE aircx_unoccupied_counts AS
SELECT q.*,
       COUNT(u.row_ordinal) AS unoccupied_count,
       SUM(CASE WHEN u.proof_state='on' THEN 1 ELSE 0 END) AS on_count
FROM aircx_daily_quality q
LEFT JOIN aircx_daily_schedule u ON u.day_ordinal=q.day_ordinal
                              AND u.parent_state='eligible' AND NOT u.occupied
GROUP BY q.day_ordinal,q.first_row,q.last_row,q.first_tick,q.last_tick,q.observed_count,
         q.eligible_count,q.target_count,q.local_day_number,q.start_midnight,q.end_midnight,
         q.missing_evidence,q.destination_row,q.emitted_tick,q.incomplete_day,q.data_gap,
         q.reason,q.no_eligible_data,q.insufficient_count;
CREATE TEMP TABLE aircx_unoccupied_percentage AS
SELECT q.*,
       CASE WHEN q.reason IS NULL AND q.unoccupied_count > 0 THEN
                 oba_fcu_primitive.op_div(
                     oba_fcu_primitive.op_mul(CAST(100 AS DOUBLE PRECISION),
                                              CAST(q.on_count AS DOUBLE PRECISION)),
                     CAST(q.unoccupied_count AS DOUBLE PRECISION))
            ELSE CAST(NULL AS DOUBLE PRECISION) END AS percentage,
       CASE WHEN q.reason IS NOT NULL THEN q.reason
            WHEN q.unoccupied_count=0 THEN 'no_unoccupied_data'
            ELSE CAST(NULL AS TEXT) END AS final_reason
FROM aircx_unoccupied_counts q WHERE q.destination_row IS NOT NULL;
CREATE TEMP TABLE aircx_unoccupied_results AS
SELECT p.*,CASE WHEN p.final_reason IS NULL THEN p.percentage > threshold.wire_value
               ELSE CAST(NULL AS BOOLEAN) END AS truth
FROM aircx_unoccupied_percentage p
JOIN aircx_parameter_wire threshold ON threshold.name='unoccupiedRunThreshold';

CREATE TEMP TABLE aircx_metric_requests AS
SELECT day_ordinal AS record_id,'meanUnoccupiedPressure' AS metric_name
FROM aircx_unoccupied_results WHERE final_reason IS NULL AND truth IS FALSE;
CREATE TEMP TABLE aircx_metric_terms AS
SELECT q.record_id,q.metric_name,
       CAST(ROW_NUMBER() OVER (PARTITION BY q.record_id ORDER BY d.row_ordinal) AS BIGINT)
           AS term_ordinal,
       p.duct_pressure AS value,CAST(NULL AS TEXT) AS issue
FROM aircx_metric_requests q
JOIN aircx_daily_schedule d ON d.day_ordinal=q.record_id
                          AND d.parent_state='eligible' AND NOT d.occupied
JOIN aircx_current_parent p ON p.row_ordinal=d.row_ordinal;
