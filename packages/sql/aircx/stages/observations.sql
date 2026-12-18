CREATE TEMP TABLE aircx_observation_sources AS
SELECT c.row_ordinal,c.tick,c.local_date,p.proof_state,p.parent_state,p.parent_reason,
       config.group_id,config.result_kind,config.condition_id,config.target_needed,
       g.collection_state AS regular_state,g.collection_reason AS regular_reason,
       e.collection_state AS econ_state,e.collection_reason AS econ_reason,
       o.gap,t.reason AS target_reason,t.mean_value AS target_value,
       CASE WHEN EXISTS(SELECT 1 FROM aircx_schedule_exception_dates x
                        WHERE x.date_label=CAST(c.local_date AS TEXT)) THEN
                 EXISTS(SELECT 1 FROM aircx_schedule_exceptions x
                        WHERE x.date_label=CAST(c.local_date AS TEXT)
                          AND x.start_minute<=c.local_minute AND c.local_minute<x.end_minute)
            ELSE EXISTS(SELECT 1 FROM aircx_schedule_weekly w
                        WHERE w.weekday=c.weekday_monday_zero
                          AND w.start_minute<=c.local_minute AND c.local_minute<w.end_minute)
            END AS occupied,
       q.qualification,q.mixing_latch,q.open_latch,q.mixing_pass,q.open_pass,
       EXISTS(SELECT 1 FROM aircx_sensor_results s WHERE s.emitted_row=c.row_ordinal
                     AND s.arithmetic_failed) AS sensor_arithmetic,
       EXISTS(SELECT 1 FROM aircx_window_results w WHERE w.emitted_row=c.row_ordinal
                     AND w.arithmetic_failed) AS window_arithmetic
FROM aircx_clock_results c
JOIN aircx_current_parent p ON p.row_ordinal=c.row_ordinal
JOIN aircx_operating_current o ON o.row_ordinal=c.row_ordinal
JOIN aircx_regular_gate g ON g.row_ordinal=c.row_ordinal
CROSS JOIN aircx_condition config
LEFT JOIN aircx_target_values t ON t.row_ordinal=c.row_ordinal
LEFT JOIN aircx_economizer_gate e ON e.row_ordinal=c.row_ordinal
LEFT JOIN aircx_sensor_qualification q ON q.row_ordinal=c.row_ordinal;

CREATE TEMP TABLE aircx_observations AS
SELECT s.*,
       CASE WHEN s.result_kind='local-date' THEN
                 CASE WHEN s.parent_state<>'eligible' THEN s.parent_state
                      WHEN s.condition_id='aircx.air.unoccupied-fan-operation'
                           THEN CASE WHEN s.occupied THEN 'leaf_not_applicable' ELSE 'collecting' END
                      WHEN s.target_value IS NULL THEN 'unknown' ELSE 'collecting' END
            WHEN s.group_id='economizer' THEN s.econ_state ELSE s.regular_state END AS collection_state,
       CASE WHEN s.result_kind<>'local-date' THEN CAST(NULL AS TEXT)
            WHEN s.parent_state<>'eligible' THEN s.parent_state
            WHEN s.condition_id='aircx.air.unoccupied-fan-operation'
                 THEN CASE WHEN s.occupied THEN 'excluded' ELSE 'eligible' END
            WHEN s.target_value IS NULL THEN 'unknown' ELSE 'eligible' END AS daily_state,
       CASE WHEN s.result_kind='local-date' THEN
                 COALESCE(s.parent_reason,CASE WHEN s.gap THEN 'data_gap' ELSE
                     COALESCE(s.target_reason,CASE
                         WHEN s.parent_state<>'eligible' THEN CAST(NULL AS TEXT)
                         WHEN s.condition_id='aircx.air.unoccupied-fan-operation'
                              THEN CASE WHEN s.occupied THEN 'leaf_not_applicable' ELSE CAST(NULL AS TEXT) END
                         WHEN s.target_value IS NULL THEN 'missing_evidence'
                         ELSE CAST(NULL AS TEXT) END) END)
            WHEN s.group_id='economizer' THEN
                 CASE WHEN s.sensor_arithmetic OR s.window_arithmetic THEN 'arithmetic_unavailable'
                      ELSE s.econ_reason END
            WHEN s.window_arithmetic THEN 'arithmetic_unavailable'
            ELSE s.regular_reason END AS reason
FROM aircx_observation_sources s;

CREATE TEMP TABLE aircx_observation_unavailable AS
SELECT row_ordinal,cohort_id,label_hex FROM aircx_current_unavailable
UNION
SELECT row_ordinal,cohort_id,label_hex FROM aircx_leaf_unavailable
UNION
SELECT t.row_ordinal,t.cohort_id,r.label_hex
FROM aircx_target_values t
JOIN aircx_roles r ON r.cohort_id=t.cohort_id
CROSS JOIN aircx_condition c
WHERE c.result_kind='local-date' AND t.reason IS NOT NULL;
