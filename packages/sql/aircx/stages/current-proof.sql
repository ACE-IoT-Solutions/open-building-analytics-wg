CREATE TEMP TABLE aircx_current_proof AS
SELECT k.row_ordinal, role.cohort_id,
       CASE WHEN config.proof_kind = 'status-any' THEN status.proof_state
            WHEN mean.reason IS NOT NULL THEN 'unknown'
            WHEN mean.mean_value > threshold.wire_value THEN 'on' ELSE 'off' END AS proof_state,
       CASE WHEN config.proof_kind = 'status-any' THEN status.reason
            WHEN mean.reason = 'arithmetic_unavailable' THEN mean.reason
            WHEN mean.reason IS NOT NULL THEN 'proof_unknown'
            ELSE CAST(NULL AS TEXT) END AS reason
FROM aircx_clock_results k
CROSS JOIN aircx_condition config
JOIN aircx_roles role ON role.is_proof
LEFT JOIN aircx_status_proof status ON status.row_ordinal = k.row_ordinal
                                  AND status.cohort_id = role.cohort_id
LEFT JOIN aircx_cohort_results mean ON mean.row_ordinal = k.row_ordinal
                                  AND mean.cohort_id = role.cohort_id
LEFT JOIN aircx_parameter_wire threshold ON threshold.name = 'operationSpeedThreshold';
