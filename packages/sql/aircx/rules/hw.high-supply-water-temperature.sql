-- Strict low-pump mean AND strict high-supply mean.
SELECT record_id, first_truth AND second_truth AS truth
FROM aircx_window_component_values;
