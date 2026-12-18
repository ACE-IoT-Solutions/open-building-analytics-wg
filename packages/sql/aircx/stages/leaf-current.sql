CREATE TEMP TABLE aircx_leaf_current_values AS
SELECT v.*, r.role_name
FROM aircx_cohort_results v
JOIN aircx_roles r ON r.cohort_id = v.cohort_id AND r.leaf_only;

CREATE TEMP TABLE aircx_regular_gate AS
SELECT o.*, leaf.mean_value AS leaf_outdoor_temperature,
       CASE WHEN NOT o.running
                 THEN CASE WHEN o.parent_state = 'unknown' THEN 'unknown' ELSE 'excluded' END
            WHEN o.group_id = 'airside' AND o.tick - o.running_since < 900000000 THEN 'warmup'
            WHEN leaf.reason IS NOT NULL THEN 'unknown'
            ELSE 'collecting' END AS collection_state,
       CASE WHEN NOT o.running THEN COALESCE(o.parent_reason, 'proof_off')
            WHEN o.group_id = 'airside' AND o.tick - o.running_since < 900000000
                 THEN CASE WHEN o.gap THEN 'data_gap' ELSE 'warmup' END
            WHEN leaf.reason IS NOT NULL THEN leaf.reason
            WHEN o.gap THEN 'data_gap'
            ELSE CAST(NULL AS TEXT) END AS collection_reason,
       leaf.cohort_id AS leaf_cohort_id
FROM aircx_operating_current o
LEFT JOIN aircx_leaf_current_values leaf ON leaf.row_ordinal = o.row_ordinal;

CREATE TEMP TABLE aircx_leaf_unavailable AS
SELECT v.row_ordinal, v.cohort_id, role.label_hex
FROM aircx_leaf_current_values v
JOIN aircx_roles role ON role.cohort_id = v.cohort_id
WHERE v.reason IS NOT NULL;
