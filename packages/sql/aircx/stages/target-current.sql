CREATE TEMP TABLE aircx_target_values AS
SELECT v.*, r.role_name
FROM aircx_cohort_results v
JOIN aircx_roles r ON r.cohort_id = v.cohort_id AND r.selected_target;
