-- Independent fully-open collector. A newly observed opening row starts its
-- clock but is NOT appended, even for a zero stabilization override.
-- Successful/failed tests both clear the bank and restart stabilization next row.
CREATE TEMP TABLE aircx_open_states AS
WITH RECURSIVE fold(
    row_ordinal, open_since, first_row, last_row, first_tick, last_tick, sample_count,
    accepted_bank, emitted_first_row, emitted_last_row, emitted_first_tick, emitted_last_tick,
    emitted_count, aborted_first_row, aborted_last_row, aborted_first_tick, aborted_last_tick,
    aborted_count, aborted_reason
) AS (
    SELECT CAST(-1 AS BIGINT), CAST(NULL AS BIGINT), CAST(NULL AS BIGINT), CAST(NULL AS BIGINT),
           CAST(NULL AS BIGINT), CAST(NULL AS BIGINT), CAST(0 AS BIGINT), CAST(NULL AS BIGINT),
           CAST(NULL AS BIGINT), CAST(NULL AS BIGINT), CAST(NULL AS BIGINT), CAST(NULL AS BIGINT),
           CAST(0 AS BIGINT), CAST(NULL AS BIGINT), CAST(NULL AS BIGINT), CAST(NULL AS BIGINT),
           CAST(NULL AS BIGINT), CAST(0 AS BIGINT), CAST(NULL AS TEXT)
    FROM aircx_open_settings
    UNION ALL
    SELECT row_now.row_ordinal,
           CASE WHEN NOT row_now.allowed OR done.emit THEN CAST(NULL AS BIGINT)
                WHEN base_state.starting THEN row_now.tick ELSE previous.open_since END,
           CASE WHEN done.emit THEN CAST(NULL AS BIGINT) ELSE appended.first_row END,
           CASE WHEN done.emit THEN CAST(NULL AS BIGINT) ELSE appended.last_row END,
           CASE WHEN done.emit THEN CAST(NULL AS BIGINT) ELSE appended.first_tick END,
           CASE WHEN done.emit THEN CAST(NULL AS BIGINT) ELSE appended.last_tick END,
           CASE WHEN done.emit THEN 0 ELSE appended.sample_count END,
           CASE WHEN can_append.accepted THEN appended.first_row ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN done.emit THEN appended.first_row ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN done.emit THEN appended.last_row ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN done.emit THEN appended.first_tick ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN done.emit THEN appended.last_tick ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN done.emit THEN appended.sample_count ELSE 0 END,
           CASE WHEN base_state.interrupted THEN previous.first_row ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN base_state.interrupted THEN previous.last_row ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN base_state.interrupted THEN previous.first_tick ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN base_state.interrupted THEN previous.last_tick ELSE CAST(NULL AS BIGINT) END,
           CASE WHEN base_state.interrupted THEN previous.sample_count ELSE 0 END,
           CASE WHEN base_state.interrupted
                THEN CASE WHEN row_now.gap THEN 'data_gap' ELSE row_now.reason END
                ELSE CAST(NULL AS TEXT) END
    FROM fold previous
    JOIN aircx_open_rows row_now ON row_now.row_ordinal = previous.row_ordinal + 1
    CROSS JOIN aircx_open_settings settings
    JOIN aircx_timer_parameters stabilization ON stabilization.name = 'openStabilizationSeconds'
    CROSS JOIN LATERAL (
        SELECT row_now.allowed AND (previous.open_since IS NULL OR row_now.gap) AS starting,
               previous.sample_count > 0 AND (row_now.gap OR NOT row_now.allowed) AS interrupted,
               CASE WHEN row_now.gap OR NOT row_now.allowed THEN 0
                    ELSE previous.sample_count END AS sample_count
    ) base_state
    CROSS JOIN LATERAL (
        SELECT row_now.allowed AND NOT base_state.starting AND aircx_primitive.timer_compare(
            row_now.tick - previous.open_since,
            stabilization.coefficient, stabilization.exponent_value, stabilization.integral_threshold,
            stabilization.denominator, stabilization.elapsed_cutoff
        ) >= 0 AS accepted
    ) can_append
    CROSS JOIN LATERAL (
        SELECT CASE WHEN can_append.accepted THEN base_state.sample_count + 1
                    ELSE base_state.sample_count END AS sample_count,
               CASE WHEN base_state.sample_count > 0 THEN previous.first_row
                    WHEN can_append.accepted THEN row_now.row_ordinal
                    ELSE CAST(NULL AS BIGINT) END AS first_row,
               CASE WHEN can_append.accepted THEN row_now.row_ordinal
                    WHEN base_state.sample_count > 0 THEN previous.last_row
                    ELSE CAST(NULL AS BIGINT) END AS last_row,
               CASE WHEN base_state.sample_count > 0 THEN previous.first_tick
                    WHEN can_append.accepted THEN row_now.tick
                    ELSE CAST(NULL AS BIGINT) END AS first_tick,
               CASE WHEN can_append.accepted THEN row_now.tick
                    WHEN base_state.sample_count > 0 THEN previous.last_tick
                    ELSE CAST(NULL AS BIGINT) END AS last_tick
    ) appended
    CROSS JOIN LATERAL (
        SELECT appended.sample_count > settings.minimum_samples_exclusive AS emit
    ) done
)
SELECT * FROM fold WHERE row_ordinal >= 0;

CREATE TEMP TABLE aircx_open_members AS
SELECT row_ordinal, accepted_bank AS first_row FROM aircx_open_states
WHERE accepted_bank IS NOT NULL;
CREATE TEMP TABLE aircx_open_events AS
SELECT s.row_ordinal AS emitted_row, c.tick AS emitted_tick,
       s.emitted_first_row AS first_row, s.emitted_last_row AS last_row,
       s.emitted_first_tick AS first_tick, s.emitted_last_tick AS last_tick,
       s.emitted_count AS sample_count
FROM aircx_open_states s
JOIN aircx_clock_results c ON c.row_ordinal = s.row_ordinal
WHERE s.emitted_count > 0;
CREATE TEMP TABLE aircx_open_aborted AS
SELECT s.row_ordinal AS interrupted_row, c.tick AS interrupted_tick,
       s.aborted_first_row AS first_row, s.aborted_last_row AS last_row,
       s.aborted_first_tick AS first_tick, s.aborted_last_tick AS last_tick,
       s.aborted_count AS sample_count, s.aborted_reason AS reason
FROM aircx_open_states s
JOIN aircx_clock_results c ON c.row_ordinal = s.row_ordinal
WHERE s.aborted_count > 0;
