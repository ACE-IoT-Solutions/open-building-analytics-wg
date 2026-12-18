-- Input: src_parameter_seed(id TEXT, seed DOUBLE PRECISION), prevalidated finite.
-- Materialization owns the separately rounded steps; no host confirmation arithmetic.
CREATE TEMP TABLE parameter_minutes AS
SELECT id, seed, oba_fcu_primitive.op_div(seed, 60::double precision) AS minutes
FROM src_parameter_seed;
CREATE TEMP TABLE parameter_effective AS
SELECT id, seed, minutes,
       oba_fcu_primitive.op_mul(seed, 60::double precision) AS reset_seconds,
       oba_fcu_primitive.op_mul(minutes, 60::double precision) AS econ_seconds
FROM parameter_minutes;
CREATE TEMP VIEW parameter_results AS
SELECT *, (NOT oba_fcu_primitive.finite_value(minutes)
           OR (seed <> 0 AND minutes = 0)
           OR NOT oba_fcu_primitive.finite_value(econ_seconds)
           OR (minutes <> 0 AND econ_seconds = 0)) AS econ_wire_error,
          (NOT oba_fcu_primitive.finite_value(reset_seconds)) AS reset_wire_error
FROM parameter_effective;
