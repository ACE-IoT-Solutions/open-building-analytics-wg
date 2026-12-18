-- Strict pump mean AND strict OAT mean, with OAT temporal sum lazy.
SELECT record_id, first_truth AND second_truth AS truth
FROM aircx_window_component_values;
