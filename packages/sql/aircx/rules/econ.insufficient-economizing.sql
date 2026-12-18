-- Damper below OR (damper at least AND thermal fraction below).
SELECT record_id, first_truth OR (second_truth AND third_truth) AS truth
FROM aircx_window_component_values;
