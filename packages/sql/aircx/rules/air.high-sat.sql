-- HIGH SAT: strict damper fraction AND strict reheat fraction; source lazy scopes.
SELECT record_id, first_truth AND second_truth AS truth
FROM aircx_window_component_values;
