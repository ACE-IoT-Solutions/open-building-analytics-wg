-- Native PostgreSQL17.12 scalar lane. Owned evaluation transaction rolls this schema back.
CREATE SCHEMA oba_schedule_scalar;
SET LOCAL search_path TO oba_schedule_scalar, pg_temp, public;
CREATE FUNCTION oba_schedule_scalar.sr_numeric(coefficient NUMERIC, dscale INTEGER)
RETURNS NUMERIC LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT coefficient * CAST('1e-' || CAST(dscale AS TEXT) AS NUMERIC)
$$;
CREATE FUNCTION oba_schedule_scalar.sr_hours(microseconds BIGINT)
RETURNS DOUBLE PRECISION LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT CAST(oba_schedule_scalar.sr_numeric(microseconds, 6) / 3600.0 AS DOUBLE PRECISION)
$$;
CREATE FUNCTION oba_schedule_scalar.sr_percent(fault_us BIGINT, covered_us BIGINT)
RETURNS DOUBLE PRECISION LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT CAST(100.0 * oba_schedule_scalar.sr_numeric(fault_us, 6) /
                NULLIF(oba_schedule_scalar.sr_numeric(covered_us, 6), 0.0) AS DOUBLE PRECISION)
$$;
CREATE FUNCTION oba_schedule_scalar.sr_percent_at_least(on_us BIGINT, known_us BIGINT, parameter_text TEXT)
RETURNS BOOLEAN LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT 100.0 * oba_schedule_scalar.sr_numeric(on_us, 6) /
           NULLIF(oba_schedule_scalar.sr_numeric(known_us, 6), 0.0) >= CAST(parameter_text AS NUMERIC)
$$;
CREATE FUNCTION oba_schedule_scalar.sr_elapsed_ge(elapsed_us BIGINT, parameter_text TEXT)
RETURNS BOOLEAN LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT oba_schedule_scalar.sr_numeric(elapsed_us, 6) >= CAST(parameter_text AS NUMERIC)
$$;
CREATE FUNCTION oba_schedule_scalar.sr_count_gt(count_value BIGINT, parameter_text TEXT)
RETURNS BOOLEAN LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT count_value > CAST(parameter_text AS NUMERIC)
$$;
CREATE FUNCTION oba_schedule_scalar.sr_count_ge(count_value BIGINT, parameter_text TEXT)
RETURNS BOOLEAN LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT count_value >= CAST(parameter_text AS NUMERIC)
$$;
CREATE FUNCTION oba_schedule_scalar.sr_motor_threshold(parameter_text TEXT)
RETURNS DOUBLE PRECISION LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT CAST(100.0 * CAST(parameter_text AS NUMERIC) - 1e-9 AS DOUBLE PRECISION)
$$;
CREATE FUNCTION oba_schedule_scalar.sr_try_double(value TEXT)
RETURNS DOUBLE PRECISION LANGUAGE plpgsql IMMUTABLE STRICT AS $$
BEGIN
    RETURN CAST(trim(value) AS DOUBLE PRECISION);
EXCEPTION WHEN invalid_text_representation OR numeric_value_out_of_range THEN
    RETURN NULL;
END
$$;
CREATE FUNCTION oba_schedule_scalar.sr_unoccupied(value TEXT)
RETURNS BOOLEAN LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT lower(trim(value)) IN
        ('unoccupied', 'unocc', 'off', 'false', 'night', 'standby', 'setback', 'no')
        OR COALESCE(oba_schedule_scalar.sr_try_double(trim(value)) <= 0.05, false)
$$;

CREATE FUNCTION oba_schedule_scalar.sr_seconds(microseconds BIGINT)
RETURNS DOUBLE PRECISION LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT CAST(oba_schedule_scalar.sr_numeric(microseconds, 6) AS DOUBLE PRECISION)
$$;
