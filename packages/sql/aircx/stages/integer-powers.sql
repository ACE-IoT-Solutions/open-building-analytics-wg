-- Exact native integer DATA for bounded timer crossproducts, both engines.
CREATE TEMP TABLE aircx_integer_powers AS
WITH RECURSIVE powers(exponent, value) AS (
    SELECT CAST(0 AS BIGINT), CAST(1 AS DECIMAL(38, 0))
    UNION ALL
    SELECT exponent + 1, CAST(value * 2 AS DECIMAL(38, 0))
    FROM powers WHERE exponent < 112
)
SELECT * FROM powers;
