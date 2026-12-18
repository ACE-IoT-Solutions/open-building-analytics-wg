-- Input flags are source INTEGER0/1; all exact sums are nonnegative microseconds.
CREATE TEMP TABLE source_totals AS
SELECT h.partition_id,
       sum(CASE WHEN h.confirmed = 1 THEN h.held_us ELSE 0 END) AS fault_us,
       sum(h.held_us) AS covered_us,
       sum(CASE WHEN h.proof_active = 1 THEN h.held_us ELSE 0 END) AS active_us,
       CASE WHEN max(s.skipped) = 1 THEN TRUE ELSE FALSE END AS skipped
FROM rt_confirmed h JOIN rt_suppression s ON h.partition_id = s.partition_id
GROUP BY h.partition_id;
CREATE TEMP VIEW rt_timeline AS
SELECT row_id, partition_id, sn_seconds(held_us) AS held_seconds, gap_after, proof_active,
       raw_fault, sn_seconds(streak_us) AS streak_elapsed, confirmed
FROM rt_confirmed ORDER BY row_id;
