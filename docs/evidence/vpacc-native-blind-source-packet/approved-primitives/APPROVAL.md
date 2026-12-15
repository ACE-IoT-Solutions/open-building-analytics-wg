# Narrow same-language primitive approval

Root approved these extractions on2026-12-15 after domain review. Python clock.py
is the corrected VPACC pure clock boundary (ASCII comma/dot, full calendar, exact
float rational codec and datetime subclass nanosecond guard). Python finite.py
extracts only finite_number; errors.py is its simple typed carrier with a corrected
docstring. No SQL literal/rendering/RSS or PostgreSQL Numeric code is included.

Rust clock.rs retains only parse_utc/float_tick and their helpers. HOUR, intervals
and exact_ratio were removed; comma support is a validated fraction-prefix
alternative after the full ASCII calendar structure. rational.rs extracts only
ratio_f64 and seconds with necessary imports. It is clock conversion support,
NEVER channel/CUSUM arithmetic. Its13606-bit work bound cannot constrain admitted
clock operands. error.rs is unchanged. Dependencies: num-bigint, num-integer,
num-traits and serde derive. Source provenance is pinned below.

Internal primitive errors/messages are not native wire errors. Map each clock
failure to invalid_timestamp at its owned pointer; map finite-cell conversion
failure at the actual consuming phase. Serialize ONLY actual native code/path.
No timer, interval fold, predicate, gate, SQL arithmetic or FDD code may be reused.

Upstream exact file SHA256 pins:

```json
{
  "python/clock.py": "bb2dfb670aaaaa8a5ef464c1cc3d4b94ef8d21b9132fd6cf23873ec3b29f8932",
  "python/errors.py": "e5a32d5aa618a2cda3751acbf83d68f0bd6f53473e7e6e7af783c035c64b829b",
  "python/literals.py": "216d7a843b569ab503a5741f14fb9e55385fc7334b10ccb0c7493f44e0d46176",
  "rust/clock.rs": "63e84377dd87e5840931defa0eda45d27127b551768b79297233e9f775b2671b",
  "rust/error.rs": "9e1ae6ee1452967119a2404f3b3587d54bcdbbce4a9a52117cf11e3023bf4865",
  "rust/numeric.rs": "bddc0581d846ff2f6ad45ec15a1c153950d94ed3e71ccc33965dd654516d8da0"
}
```
