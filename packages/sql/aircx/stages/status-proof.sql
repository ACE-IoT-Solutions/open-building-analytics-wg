-- Status-any does not average and never turns a fractional status into OFF.
-- Known ON wins unknown; no ON plus any unknown is unknown; otherwise OFF.
-- Operands are already scoped to the explicit proof cohort and row.
CREATE TEMP TABLE aircx_status_proof AS
SELECT row_ordinal, cohort_id,
       CASE WHEN MAX(CASE WHEN known AND value = 1 THEN 1 ELSE 0 END) = 1 THEN 'on'
            WHEN MIN(CASE WHEN known THEN 1 ELSE 0 END) = 0 THEN 'unknown'
            ELSE 'off' END AS proof_state,
       CASE WHEN MAX(CASE WHEN known AND value = 1 THEN 1 ELSE 0 END) = 1
                      OR MIN(CASE WHEN known THEN 1 ELSE 0 END) = 1
            THEN CAST(NULL AS TEXT) ELSE 'proof_unknown' END AS reason
FROM aircx_scoped_members
GROUP BY row_ordinal, cohort_id;
