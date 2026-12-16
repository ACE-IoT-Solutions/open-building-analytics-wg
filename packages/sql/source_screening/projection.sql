__ORIGINAL_CTES__,
source_summary AS (
__ORIGINAL_SUMMARY__
),
totals AS (
  SELECT COUNT(*) AS row_count,
    COALESCE(SUM(held_seconds),0.0) AS covered,
    COALESCE(__ACTIVE__,0.0) AS active,
    COALESCE(SUM(CASE WHEN confirmed=1 THEN held_seconds ELSE 0.0 END),0.0) AS fault
  FROM final
),
suppressed AS (
  SELECT row_count, __NO_PROOF__ AS no_proof,
    CASE WHEN __NO_PROOF__ THEN 0.0 ELSE covered END AS covered,
    CASE WHEN __NO_PROOF__ THEN 0.0 ELSE active END AS active,
    CASE WHEN __NO_PROOF__ THEN 0.0 ELSE fault END AS fault
  FROM totals
)
SELECT json_build_object(
  'profileId','__PROFILE__',
  'raw',(SELECT COALESCE(json_agg(raw_fault=1 ORDER BY timestamp_utc),'[]'::json) FROM final),
  'confirmed',(SELECT COALESCE(json_agg(confirmed=1 ORDER BY timestamp_utc),'[]'::json) FROM final),
  'summary',json_build_object(
    'status',CASE WHEN row_count=0 OR no_proof OR active<=0 THEN 'not_assessed'
                  WHEN fault>0 THEN 'fault' ELSE 'pass' END,
    'reason',CASE WHEN row_count=0 THEN 'no_data' WHEN no_proof THEN 'source_no_run_proof'
                  WHEN active<=0 THEN 'no_active_time' ELSE NULL END,
    'activeSeconds',active::double precision,
    'coveredSeconds',covered::double precision,
    'faultSeconds',fault::double precision),
  'sourceSummary',(SELECT json_build_object('faultHours',fault_hours::text,
    'coveredHours',covered_hours::text,'faultPercent',fault_pct::text__SOURCE_ACTIVE__)
    FROM source_summary)
) FROM suppressed;
