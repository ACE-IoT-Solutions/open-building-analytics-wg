-- Descending temporal damper halves: strict upper AND strict lower means.
SELECT record_id, first_truth AND second_truth AS truth
FROM aircx_window_component_values;
