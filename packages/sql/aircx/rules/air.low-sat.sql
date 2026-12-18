-- LOW SAT: strict reheat fraction, then strict temporal mean; second metric is lazy.
SELECT record_id, first_truth AND second_truth AS truth
FROM aircx_window_component_values;
