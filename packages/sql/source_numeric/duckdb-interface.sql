-- Exact comparison supports arbitrary literal scales; never powers10 of scale324.
CREATE MACRO sn_elapsed_ge(microseconds, parameter_literal) AS (
    sn_decimal_compare(sn_decimal_text(CAST(microseconds AS VARCHAR), 6, false),
                       parameter_literal) >= 0
);
CREATE MACRO sn_divide_text(n_coefficient, n_scale, d_coefficient, d_scale) AS (
    sn_numeric_divide_text(n_coefficient, n_scale, d_coefficient, d_scale)
);

CREATE MACRO sn_seconds(microseconds) AS (
    CAST(sn_decimal_text(CAST(microseconds AS VARCHAR), 6, false) AS DOUBLE)
);
