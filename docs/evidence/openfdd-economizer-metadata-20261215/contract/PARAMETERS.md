# Canonical controls and original source literals

metadata/ECON-*.json preserves the complete source registry and tuning catalog objects.
The source SQL is primary. Parameter names other than the timer are the catalog keys,
with the same units, inclusive bounds and defaults. Temperatures are Celsius; differences
are kelvin; damper, valve and minimum-OA controls are percent. No Fahrenheit or fraction
conversion is introduced.

The canonical timer key is confirmationSeconds. It replaces the wire-only confirm_min
key: source default and bounds are the catalog minutes multiplied by 60. A caller must
not supply confirm_min. Resolve canonical finite binary64 seconds, convert once by /60,
then reproduce the original renderer's confirm_min*60 and literal spelling. Preserve
that binary64 operation order. Refuse a positive input whose conversion underflows to
zero as invalid_parameter /params/confirmationSeconds; do not silently disable the timer.

pollSeconds is a canonical control in params, default 300, finite binary64 in [1,86400].
Its upper limit is an explicit OBA API bound, not an upstream maximum. It chooses the
source row count, never synthetic sampling or held intervals. The source startup constant
is 600 seconds for the five gated conditions; N=max(1,ceil(600/pollSeconds)). ECON-2
does not execute a startup stage even if the renderer resolves unused defaults.

params=None requests defaults. Any other root must be a mapping/object. False, zero,
empty string and a list are not defaults. Per-key values must be finite real binary64,
not booleans, decimal strings or arbitrary-precision numbers outside that domain. No
integer or UI-step grid is imposed. In particular require_run_proof accepts fractional
numeric values; its gate is enabled at >=0.5. Values outside source bounds refuse.

The original special alias require_operational_gate is accepted for require_run_proof;
the current key wins if both are explicitly supplied. Retired startup_delay_min and
minimum_active_coverage_pct are refused, not evaluated or migrated silently. Unknown
keys refuse. Do not add a source-wire bypass or permit overriding fixed constants.

The original renderer spells a whole binary64 value with integer text; otherwise it
uses Python's shortest round-trip repr, including its scientific notation boundary and
exponent spelling. SQL literal kind matters: integer, bigint and NUMERIC have different
routes. Do not normalize the literal into a different text/type or round all controls
to six decimals. The pure admitted literal primitives are available for reuse.

All current-row sensor arithmetic in these six comparisons follows original float8
operation order and overflow behavior. Timer, held and aggregate arithmetic follows
PostgreSQL's exact microsecond/NUMERIC semantics. No source RSS rule is introduced.
Do not reuse a canonical G36 temporal fold, coverage gate or parameter fanout.
