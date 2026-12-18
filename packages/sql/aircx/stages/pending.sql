CREATE TEMP TABLE aircx_pending AS
SELECT c.selected_collector AS collector_id,'window' AS kind,s.first_tick,s.last_tick,
       s.sample_count,
       CASE WHEN aircx_primitive.timer_compare(s.last_tick-s.first_tick,p.coefficient,
                     p.exponent_value,p.integral_threshold,p.denominator,p.elapsed_cutoff)>=0
                     AND s.sample_count<minimum.wire_value THEN 'insufficient_count'
            ELSE 'window_pending' END AS reason,
       CAST(NULL AS BIGINT) AS day_ordinal
FROM aircx_selected_states s CROSS JOIN aircx_condition c
JOIN aircx_timer_parameters p ON p.name='analysisWindowSeconds'
JOIN aircx_parameter_wire minimum ON minimum.name='minimumSamples'
WHERE s.row_ordinal=(SELECT MAX(row_ordinal) FROM aircx_selected_states) AND s.sample_count>0
UNION ALL
SELECT c.selected_collector,'window',CAST(NULL AS BIGINT),CAST(NULL AS BIGINT),
       CAST(0 AS BIGINT),'warmup',CAST(NULL AS BIGINT)
FROM aircx_operating_current o CROSS JOIN aircx_condition c
WHERE c.group_id='airside' AND c.result_kind='window'
  AND o.row_ordinal=(SELECT MAX(row_ordinal) FROM aircx_operating_current)
  AND o.running_since IS NOT NULL AND o.tick-o.running_since<900000000
  AND NOT EXISTS(SELECT 1 FROM aircx_selected_states s WHERE s.row_ordinal=o.row_ordinal
                 AND s.sample_count>0)
UNION ALL
SELECT 'econ.sensor.mixing','window',s.first_tick,s.last_tick,s.sample_count,
       CASE WHEN aircx_primitive.timer_compare(s.last_tick-s.first_tick,p.coefficient,
                     p.exponent_value,p.integral_threshold,p.denominator,p.elapsed_cutoff)>=0
                     AND s.sample_count<minimum.wire_value THEN 'insufficient_count'
            ELSE 'window_pending' END,CAST(NULL AS BIGINT)
FROM aircx_mixing_states s
JOIN aircx_timer_parameters p ON p.name='mixingWindowSeconds'
JOIN aircx_parameter_wire minimum ON minimum.name='mixingMinimumSamples'
WHERE s.row_ordinal=(SELECT MAX(row_ordinal) FROM aircx_mixing_states) AND s.sample_count>0
UNION ALL
SELECT 'econ.sensor.fully-open','window',s.first_tick,s.last_tick,s.sample_count,
       CASE WHEN s.sample_count>0 THEN 'window_pending' ELSE 'warmup' END,CAST(NULL AS BIGINT)
FROM aircx_open_states s
WHERE s.row_ordinal=(SELECT MAX(row_ordinal) FROM aircx_open_states)
  AND (s.sample_count>0 OR s.open_since IS NOT NULL)
UNION ALL
SELECT c.selected_collector,'local-date',d.first_tick,d.last_tick,d.observed_count,
       'incomplete_day',d.day_ordinal
FROM aircx_daily_quality d CROSS JOIN aircx_condition c
WHERE d.destination_row IS NULL;

CREATE TEMP TABLE aircx_aborted AS
SELECT c.selected_collector AS collector_id,a.* FROM aircx_selected_aborted a
CROSS JOIN aircx_condition c
UNION ALL SELECT 'econ.sensor.mixing',a.* FROM aircx_mixing_aborted a
UNION ALL SELECT 'econ.sensor.fully-open',a.* FROM aircx_open_aborted a;
