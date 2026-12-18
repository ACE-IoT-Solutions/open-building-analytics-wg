-- Both independent collector verdict streams are already evaluated, with their
-- actual emitted row. This chronological scan applies only events at that row;
-- it never exposes future tests to downstream eligibility.
CREATE TEMP TABLE aircx_sensor_state AS
WITH RECURSIVE fold(
    row_ordinal, mixing_latch, open_latch, mixing_pass, open_pass,
    mixing_expired, open_expired, open_needed
) AS (
    SELECT CAST(-1 AS BIGINT), FALSE, FALSE, CAST(NULL AS BIGINT), CAST(NULL AS BIGINT),
           FALSE, FALSE, FALSE
    FROM aircx_condition WHERE group_id = 'economizer'
    UNION ALL
    SELECT row_now.row_ordinal,
           CASE WHEN mixing.status = 'pass' THEN FALSE WHEN mixing.status = 'fault' THEN TRUE
                ELSE previous.mixing_latch END,
           CASE WHEN opened.status = 'pass' THEN FALSE WHEN opened.status = 'fault' THEN TRUE
                ELSE previous.open_latch END,
           CASE WHEN mixing.status = 'pass' THEN row_now.tick WHEN mixing.status = 'fault'
                     THEN CAST(NULL AS BIGINT) ELSE base_state.mixing_pass END,
           CASE WHEN opened.status = 'pass' THEN row_now.tick WHEN opened.status = 'fault'
                     THEN CAST(NULL AS BIGINT) ELSE base_state.open_pass END,
           CASE WHEN mixing.status = 'pass' THEN FALSE ELSE base_state.mixing_expired END,
           CASE WHEN opened.status = 'pass' THEN FALSE ELSE base_state.open_expired END,
           row_now.open_needed
    FROM fold previous
    JOIN aircx_sensor_rows row_now ON row_now.row_ordinal = previous.row_ordinal + 1
    LEFT JOIN aircx_sensor_results mixing ON mixing.emitted_row = row_now.row_ordinal
                                         AND mixing.test_id = 'mixing'
    LEFT JOIN aircx_sensor_results opened ON opened.emitted_row = row_now.row_ordinal
                                         AND opened.test_id = 'fullyOpen'
    CROSS JOIN LATERAL (
        SELECT
            CASE WHEN row_now.clear_all OR (previous.mixing_pass IS NOT NULL
                      AND row_now.tick - previous.mixing_pass > 3600000000)
                 THEN CAST(NULL AS BIGINT) ELSE previous.mixing_pass END AS mixing_pass,
            CASE WHEN row_now.clear_all OR NOT row_now.open_needed OR (previous.open_pass IS NOT NULL
                      AND row_now.tick - previous.open_pass > 3600000000)
                 THEN CAST(NULL AS BIGINT) ELSE previous.open_pass END AS open_pass,
            CASE WHEN row_now.clear_all THEN FALSE
                 WHEN previous.mixing_pass IS NOT NULL
                      AND row_now.tick - previous.mixing_pass > 3600000000 THEN TRUE
                 ELSE previous.mixing_expired END AS mixing_expired,
            CASE WHEN row_now.clear_all OR NOT row_now.open_needed THEN FALSE
                 WHEN previous.open_pass IS NOT NULL
                      AND row_now.tick - previous.open_pass > 3600000000 THEN TRUE
                 ELSE previous.open_expired END AS open_expired
    ) base_state
)
SELECT * FROM fold WHERE row_ordinal >= 0;

CREATE TEMP TABLE aircx_sensor_qualification AS
SELECT *, CASE WHEN mixing_latch OR open_latch THEN 'blocked_problem'
               WHEN mixing_pass IS NOT NULL AND (NOT open_needed OR open_pass IS NOT NULL)
                    THEN 'qualified'
               ELSE 'unknown' END AS qualification,
          CASE WHEN mixing_latch OR open_latch THEN 'sensor_problem'
               WHEN mixing_pass IS NOT NULL AND (NOT open_needed OR open_pass IS NOT NULL)
                    THEN CAST(NULL AS TEXT)
               WHEN mixing_expired OR (open_needed AND open_expired) THEN 'sensor_stale'
               ELSE 'sensor_unknown' END AS reason
FROM aircx_sensor_state;
