-- Direct joins select each source Boolean; aggregation never selects a DOUBLE.
CREATE TEMP TABLE aircx_window_component_values AS
SELECT r.record_id,a.truth AS first_truth,b.truth AS second_truth,c.truth AS third_truth
FROM aircx_window_records r
LEFT JOIN aircx_window_components a ON a.record_id=r.record_id AND a.component_order=1
LEFT JOIN aircx_window_components b ON b.record_id=r.record_id AND b.component_order=2
LEFT JOIN aircx_window_components c ON c.record_id=r.record_id AND c.component_order=3;
