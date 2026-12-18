-- Constant-size chronological bank state. No row/value array is copied per step.
-- This stage only selects real accepted memberships and terminal/abort events;
-- later ordered metric stages evaluate the actual tagged rows.
-- Settings: collector_id, check_before_append, retain_short, has_max_span,
--           window_parameter, maximum_parameter, minimum_samples.
-- Rows: row_ordinal,tick,eligible,gap,reason. Exactly one settings row per run.
CREATE TEMP TABLE aircx_bank_states AS
WITH RECURSIVE fold(
    row_ordinal, first_row, last_row, first_tick, last_tick, sample_count, accepted_bank,
    emitted_first_row, emitted_last_row, emitted_first_tick, emitted_last_tick,
    emitted_count, emitted_reason,
    aborted_first_row, aborted_last_row, aborted_first_tick, aborted_last_tick,
    aborted_count, aborted_reason
) AS (
    SELECT CAST(-1 AS BIGINT), CAST(NULL AS BIGINT), CAST(NULL AS BIGINT),
           CAST(NULL AS BIGINT), CAST(NULL AS BIGINT), CAST(0 AS BIGINT), CAST(NULL AS BIGINT),
           CAST(NULL AS BIGINT), CAST(NULL AS BIGINT), CAST(NULL AS BIGINT), CAST(NULL AS BIGINT),
           CAST(0 AS BIGINT), CAST(NULL AS TEXT),
           CAST(NULL AS BIGINT), CAST(NULL AS BIGINT), CAST(NULL AS BIGINT), CAST(NULL AS BIGINT),
           CAST(0 AS BIGINT), CAST(NULL AS TEXT)
    FROM aircx_collector_settings
    UNION ALL
    SELECT current.row_ordinal,
           CASE WHEN done.emit AND NOT settings.check_before_append THEN CAST(NULL AS BIGINT)
                WHEN done.emit AND settings.check_before_append THEN current.row_ordinal
                ELSE appended.first_row END,
           CASE WHEN done.emit AND NOT settings.check_before_append THEN CAST(NULL AS BIGINT)
                ELSE appended.last_row END,
           CASE WHEN done.emit AND NOT settings.check_before_append THEN CAST(NULL AS BIGINT)
                WHEN done.emit AND settings.check_before_append THEN current.tick
                ELSE appended.first_tick END,
           CASE WHEN done.emit AND NOT settings.check_before_append THEN CAST(NULL AS BIGINT)
                ELSE appended.last_tick END,
           CASE WHEN done.emit THEN CASE WHEN settings.check_before_append THEN 1 ELSE 0 END
                ELSE appended.sample_count END,
           CASE WHEN NOT current.eligible THEN CAST(NULL AS BIGINT)
                WHEN done.emit AND settings.check_before_append THEN current.row_ordinal
                ELSE appended.first_row END,
           CASE WHEN done.emit THEN tested.first_row ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN done.emit THEN tested.last_row ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN done.emit THEN tested.first_tick ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN done.emit THEN tested.last_tick ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN done.emit THEN tested.sample_count ELSE 0 END,
           done.terminal_reason,
           CASE WHEN base_state.was_interrupted THEN previous.first_row ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN base_state.was_interrupted THEN previous.last_row ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN base_state.was_interrupted THEN previous.first_tick ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN base_state.was_interrupted THEN previous.last_tick ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN base_state.was_interrupted THEN previous.sample_count ELSE 0 END,
           CASE WHEN base_state.was_interrupted THEN
                CASE WHEN current.gap THEN 'data_gap' ELSE current.reason END
                ELSE CAST(NULL AS TEXT) END
    FROM fold previous
    JOIN aircx_collection_rows current ON current.row_ordinal = previous.row_ordinal + 1
    CROSS JOIN aircx_collector_settings settings
    JOIN aircx_timer_parameters duration ON duration.name = settings.window_parameter
    LEFT JOIN aircx_timer_parameters maximum ON maximum.name = settings.maximum_parameter
    CROSS JOIN LATERAL (
        SELECT previous.sample_count > 0 AND (current.gap OR NOT current.eligible) AS was_interrupted,
               CASE WHEN current.gap OR NOT current.eligible THEN 0
                    ELSE previous.sample_count END AS sample_count,
               CASE WHEN current.gap OR NOT current.eligible THEN CAST(NULL AS BIGINT)
                    ELSE previous.first_row END AS first_row,
               CASE WHEN current.gap OR NOT current.eligible THEN CAST(NULL AS BIGINT)
                    ELSE previous.last_row END AS last_row,
               CASE WHEN current.gap OR NOT current.eligible THEN CAST(NULL AS BIGINT)
                    ELSE previous.first_tick END AS first_tick,
               CASE WHEN current.gap OR NOT current.eligible THEN CAST(NULL AS BIGINT)
                    ELSE previous.last_tick END AS last_tick
    ) base_state
    CROSS JOIN LATERAL (
        SELECT CASE WHEN current.eligible THEN base_state.sample_count + 1 ELSE 0 END AS sample_count,
               CASE WHEN NOT current.eligible THEN CAST(NULL AS BIGINT)
                    WHEN base_state.sample_count = 0 THEN current.row_ordinal
                    ELSE base_state.first_row END AS first_row,
               CASE WHEN current.eligible THEN current.row_ordinal ELSE CAST(NULL AS BIGINT) END AS last_row,
               CASE WHEN NOT current.eligible THEN CAST(NULL AS BIGINT)
                    WHEN base_state.sample_count = 0 THEN current.tick
                    ELSE base_state.first_tick END AS first_tick,
               CASE WHEN current.eligible THEN current.tick ELSE CAST(NULL AS BIGINT) END AS last_tick
    ) appended
    CROSS JOIN LATERAL (
        SELECT CASE WHEN settings.check_before_append THEN base_state.first_row
                    ELSE appended.first_row END AS first_row,
               CASE WHEN settings.check_before_append THEN base_state.last_row
                    ELSE appended.last_row END AS last_row,
               CASE WHEN settings.check_before_append THEN base_state.first_tick
                    ELSE appended.first_tick END AS first_tick,
               CASE WHEN settings.check_before_append THEN base_state.last_tick
                    ELSE appended.last_tick END AS last_tick,
               CASE WHEN settings.check_before_append THEN base_state.sample_count
                    ELSE appended.sample_count END AS sample_count
    ) tested
    CROSS JOIN LATERAL (
        SELECT current.eligible AND tested.sample_count > 0 AND settings.has_max_span
                   AND aircx_primitive.timer_compare(
                       tested.last_tick - tested.first_tick,
                       maximum.coefficient, maximum.exponent_value, maximum.integral_threshold,
                       maximum.denominator, maximum.elapsed_cutoff
                   ) >= 0 AS maximum_ready,
               current.eligible AND tested.sample_count > 0 AND aircx_primitive.timer_compare(
                   tested.last_tick - tested.first_tick,
                   duration.coefficient, duration.exponent_value, duration.integral_threshold,
                   duration.denominator, duration.elapsed_cutoff
               ) >= 0 AS duration_ready
    ) readiness
    CROSS JOIN LATERAL (
        SELECT readiness.maximum_ready OR (readiness.duration_ready
                   AND (tested.sample_count >= settings.minimum_samples OR NOT settings.retain_short))
                   AS emit,
               CASE WHEN readiness.maximum_ready THEN 'maximum_span_exceeded'
                    WHEN readiness.duration_ready AND tested.sample_count < settings.minimum_samples
                         AND NOT settings.retain_short THEN 'insufficient_count'
                    ELSE CAST(NULL AS TEXT) END AS terminal_reason
    ) done
)
SELECT * FROM fold WHERE row_ordinal >= 0;

CREATE TEMP TABLE aircx_bank_members AS
SELECT row_ordinal, accepted_bank AS first_row
FROM aircx_bank_states WHERE accepted_bank IS NOT NULL;
CREATE TEMP TABLE aircx_bank_events AS
SELECT s.row_ordinal AS emitted_row, c.tick AS emitted_tick,
       s.emitted_first_row AS first_row, s.emitted_last_row AS last_row,
       s.emitted_first_tick AS first_tick, s.emitted_last_tick AS last_tick,
       s.emitted_count AS sample_count, s.emitted_reason AS reason
FROM aircx_bank_states s
JOIN aircx_clock_results c ON c.row_ordinal = s.row_ordinal
WHERE s.emitted_count > 0;
CREATE TEMP TABLE aircx_bank_aborted AS
SELECT s.row_ordinal AS interrupted_row, c.tick AS interrupted_tick,
       s.aborted_first_row AS first_row, s.aborted_last_row AS last_row,
       s.aborted_first_tick AS first_tick, s.aborted_last_tick AS last_tick,
       s.aborted_count AS sample_count, s.aborted_reason AS reason
FROM aircx_bank_states s
JOIN aircx_clock_results c ON c.row_ordinal = s.row_ordinal
WHERE s.aborted_count > 0;
