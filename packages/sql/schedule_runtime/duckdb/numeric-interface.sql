-- Same scalar interface as the native PostgreSQL source lane.
CREATE OR REPLACE MACRO sr_hours(microseconds) AS (
    CAST(sr_numeric_divide_text(microseconds, 6, 36000, 1) AS DOUBLE)
);
CREATE OR REPLACE MACRO sr_percent(fault_us, covered_us) AS (
    CAST(sr_numeric_divide_text(CAST(fault_us AS HUGEINT) * 1000, 7, covered_us, 6) AS DOUBLE)
);
CREATE OR REPLACE MACRO sr_percent_at_least(on_us, known_us, parameter_literal) AS (
    sr_decimal_compare(
        sr_numeric_divide_text(CAST(on_us AS HUGEINT) * 1000, 7, known_us, 6),
        parameter_literal
    ) >= 0
);
CREATE OR REPLACE MACRO sr_elapsed_ge(elapsed_us, parameter_literal) AS (
    sr_decimal_compare(sr_decimal_text(CAST(elapsed_us AS VARCHAR), 6, false), parameter_literal) >= 0
);
CREATE OR REPLACE MACRO sr_count_gt(count_value, parameter_literal) AS (
    sr_decimal_compare(CAST(count_value AS VARCHAR), parameter_literal) > 0
);
CREATE OR REPLACE MACRO sr_count_ge(count_value, parameter_literal) AS (
    sr_decimal_compare(CAST(count_value AS VARCHAR), parameter_literal) >= 0
);

CREATE OR REPLACE MACRO sr_seconds(microseconds) AS (
    CAST(sr_decimal_text(CAST(microseconds AS VARCHAR), 6, false) AS DOUBLE)
);
