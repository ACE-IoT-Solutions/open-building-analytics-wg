-- Observed local-date islands, not fabricated midnight closes and not a GROUP
-- over the whole batch's date labels. Destination quality belongs to the new row.
CREATE TEMP TABLE aircx_daily_links AS
SELECT c.*, p.parent_state, p.parent_reason, p.proof_state,
       o.gap, t.mean_value AS target_value, t.reason AS target_reason,
       CASE WHEN LAG(c.local_day_number) OVER (ORDER BY c.row_ordinal)
                       IS DISTINCT FROM c.local_day_number THEN 1 ELSE 0 END AS starts_day
FROM aircx_clock_results c
JOIN aircx_current_parent p ON p.row_ordinal = c.row_ordinal
JOIN aircx_operating_current o ON o.row_ordinal = c.row_ordinal
LEFT JOIN aircx_target_values t ON t.row_ordinal = c.row_ordinal
CROSS JOIN aircx_condition config
WHERE config.result_kind = 'local-date';

CREATE TEMP TABLE aircx_daily_rows AS
SELECT *, CAST(SUM(starts_day) OVER (
    ORDER BY row_ordinal ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
) AS BIGINT) AS day_ordinal
FROM aircx_daily_links;

CREATE TEMP TABLE aircx_daily_shape AS
SELECT d.day_ordinal,
       MIN(d.row_ordinal) AS first_row, MAX(d.row_ordinal) AS last_row,
       MIN(d.tick) AS first_tick, MAX(d.tick) AS last_tick,
       COUNT(*) AS observed_count,
       SUM(CASE WHEN d.parent_state = 'eligible' THEN 1 ELSE 0 END) AS eligible_count,
       SUM(CASE WHEN d.parent_state = 'eligible' AND d.target_value IS NOT NULL
                     AND d.target_reason IS NULL THEN 1 ELSE 0 END) AS target_count,
       MIN(d.local_day_number) AS local_day_number,
       MIN(d.start_midnight) AS start_midnight, MIN(d.end_midnight) AS end_midnight,
       MAX(CASE WHEN d.parent_state = 'unknown' THEN 1
                WHEN settings.target_needed AND d.parent_state = 'eligible'
                      AND (NOT settings.target_bound OR d.target_reason IS NOT NULL)
                     THEN 1 ELSE 0 END) = 1 AS missing_evidence
FROM aircx_daily_rows d
CROSS JOIN aircx_daily_settings settings
GROUP BY d.day_ordinal;

CREATE TEMP TABLE aircx_daily_group_next AS
SELECT *, LEAD(first_row) OVER (ORDER BY day_ordinal) AS destination_row
FROM aircx_daily_shape;

CREATE TEMP TABLE aircx_daily_quality_base AS
SELECT s.*, destination.tick AS emitted_tick,
       s.first_tick <> s.start_midnight AS incomplete_day,
       COALESCE(destination.gap, FALSE) OR EXISTS (
           SELECT 1 FROM aircx_daily_rows day_row
           WHERE day_row.day_ordinal = s.day_ordinal
                 AND day_row.row_ordinal > s.first_row AND day_row.gap
       ) AS data_gap
FROM aircx_daily_group_next s
LEFT JOIN aircx_operating_current destination ON destination.row_ordinal = s.destination_row;

CREATE TEMP TABLE aircx_daily_quality AS
SELECT q.*,
       CASE WHEN q.data_gap THEN 'data_gap'
            WHEN q.incomplete_day THEN 'incomplete_day'
            WHEN q.missing_evidence THEN 'missing_evidence'
            WHEN q.eligible_count = 0 THEN 'no_eligible_data'
            WHEN q.eligible_count < minimum.wire_value
                   OR (settings.target_needed AND q.target_count < minimum.wire_value)
                 THEN 'insufficient_count'
            ELSE CAST(NULL AS TEXT) END AS reason,
       NOT q.data_gap AND NOT q.incomplete_day AND NOT q.missing_evidence
           AND q.eligible_count = 0 AS no_eligible_data,
       NOT q.data_gap AND NOT q.incomplete_day AND NOT q.missing_evidence
           AND q.eligible_count > 0
           AND (q.eligible_count < minimum.wire_value
                OR (settings.target_needed AND q.target_count < minimum.wire_value))
           AS insufficient_count
FROM aircx_daily_quality_base q
CROSS JOIN aircx_daily_settings settings
JOIN aircx_parameter_wire minimum ON minimum.name = 'minimumSamples';

-- Stable first-in-source-order extrema, including equal +0/-0 observations.
CREATE TEMP TABLE aircx_daily_target_ranks AS
SELECT day_ordinal, row_ordinal, target_value,
       ROW_NUMBER() OVER (PARTITION BY day_ordinal ORDER BY target_value, row_ordinal) AS ascending_rank,
       ROW_NUMBER() OVER (PARTITION BY day_ordinal ORDER BY target_value DESC, row_ordinal) AS descending_rank
FROM aircx_daily_rows
WHERE parent_state = 'eligible' AND target_reason IS NULL AND target_value IS NOT NULL;

CREATE TEMP TABLE aircx_daily_target_range AS
SELECT q.day_ordinal,
       CASE WHEN low.row_ordinal IS NULL THEN CAST(NULL AS DOUBLE PRECISION)
            ELSE oba_fcu_primitive.op_sub(high.target_value, low.target_value) END AS attempted_range,
       CASE WHEN low.row_ordinal IS NULL
                 THEN CASE WHEN q.reason = 'no_eligible_data' THEN q.reason ELSE 'missing_evidence' END
            WHEN (oba_fcu_primitive.finite_value(
                     oba_fcu_primitive.op_sub(high.target_value, low.target_value)) IS NOT TRUE)
                 THEN 'arithmetic_unavailable'
            ELSE CAST(NULL AS TEXT) END AS range_reason
FROM aircx_daily_quality q
LEFT JOIN aircx_daily_target_ranks low ON low.day_ordinal = q.day_ordinal AND low.ascending_rank = 1
LEFT JOIN aircx_daily_target_ranks high ON high.day_ordinal = q.day_ordinal AND high.descending_rank = 1
WHERE q.destination_row IS NOT NULL;
