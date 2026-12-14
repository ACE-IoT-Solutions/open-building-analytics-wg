-- OBA projection only. The source CTEs and summary SELECT remain literal renderer output.
__ORIGINAL_CTES__,
source_summary AS (
__ORIGINAL_SUMMARY__
),
source_totals AS (
  SELECT COUNT(*) AS sample_count,
    COALESCE(SUM(held_seconds),0) AS held,
    COALESCE(SUM(CASE WHEN proof_active=1 THEN held_seconds ELSE 0.0 END),0) AS active,
    COALESCE(SUM(CASE WHEN confirmed=1 THEN held_seconds ELSE 0.0 END),0) AS internal_fault,
    (SELECT MAX(cov_pct) FROM cov) AS cov_pct,
    (SELECT MAX(no_run_proof) FROM rp) AS no_proof
  FROM final
),
projection AS (
  SELECT *,
    CASE WHEN sample_count=0 OR no_proof=1 THEN 0 ELSE held END AS covered_seconds,
    CASE WHEN sample_count=0 OR no_proof=1 THEN 0 ELSE active END AS active_seconds,
    CASE WHEN sample_count=0 OR no_proof=1 OR cov_pct<__FLOOR__ THEN 0 ELSE internal_fault END AS fault_seconds,
    CASE WHEN sample_count=0 THEN 'not_assessed'
      WHEN (SELECT fault_hours IS NULL OR fault_pct IS NULL FROM source_summary) THEN 'not_assessed'
      WHEN cov_pct<__FLOOR__ OR active<=0 THEN 'not_assessed'
      WHEN internal_fault>0 THEN 'fault' ELSE 'pass' END AS status,
    CASE WHEN sample_count=0 THEN 'no_data'
      WHEN (SELECT fault_hours IS NULL OR fault_pct IS NULL FROM source_summary) THEN 'source_no_run_proof'
      WHEN cov_pct<__FLOOR__ THEN 'source_insufficient_running_samples'
      WHEN active<=0 THEN 'no_active_time' ELSE NULL END AS reason
  FROM source_totals
)
SELECT jsonb_build_object(
  'profileId','openfdd-postgres-16b34032-v1',
  'raw',COALESCE((SELECT jsonb_agg(raw_fault=1 ORDER BY timestamp_utc) FROM final),'[]'::jsonb),
  'confirmed',COALESCE((SELECT jsonb_agg(confirmed=1 ORDER BY timestamp_utc) FROM final),'[]'::jsonb),
  'summary',jsonb_build_object('status',status,'reason',reason,
    'faultSeconds',fault_seconds::float8,'coveredSeconds',covered_seconds::float8,'activeSeconds',active_seconds::float8),
  'sourceSummary',(SELECT jsonb_build_object('faultHours',fault_hours::text,
    'coveredHours',covered_hours::text,'activeHours',active_hours::text,'faultPercent',fault_pct::text) FROM source_summary),
  'diagnostics',jsonb_build_object(
    'heldMicroseconds',COALESCE((SELECT jsonb_agg(trunc(held_seconds*1000000,0)::text ORDER BY timestamp_utc) FROM final),'[]'::jsonb),
    'proofActive',COALESCE((SELECT jsonb_agg(proof_active ORDER BY timestamp_utc) FROM final),'[]'::jsonb),
    'sourceState',__FC4_DIAGNOSTICS__),
  'sourceExecution',jsonb_build_object(
    'internalConfirmedHeldSeconds',internal_fault::text,
    'internalConfirmedHeldMicroseconds',trunc(internal_fault*1000000,0)::text,
    'coveredMicroseconds',trunc(covered_seconds*1000000,0)::text,
    'activeMicroseconds',trunc(active_seconds*1000000,0)::text,
    'faultMicroseconds',trunc(fault_seconds*1000000,0)::text,
    'runningSamplePercent',cov_pct,'noRunProof',no_proof,
    'effectiveSqlLiterals',__LITERAL_TYPES__)
) FROM projection;
