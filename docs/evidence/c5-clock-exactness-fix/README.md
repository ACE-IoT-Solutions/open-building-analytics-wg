# Exact fractional-token admission correction

The immutable C5 metadata freeze `2fce1ef6ae638caa5c05a04fed6ff13ccabf6b9a57e8559ec3cdbb15bddfea8b` is preserved. Its datetime parser accepted nonzero submicrosecond tails after truncation. `before.json` records the actual acceptance of three off-grid clock spellings before this correction.

The corrected metadata validator inspects every dot/comma fractional digit before parsing. Nonzero fractions are refused; exact whole-second tokens and all-zero fractional tails retain admission. No input, expected result, calibration, card, diagram, CUSUM arithmetic or native implementation changes. Ten independent static clock controls cover both the failure and exact-clock compatibility. The complete focused metadata/static-bank batch passed 249 tests in 2.64 seconds; Ruff and Pyrefly passed. These are metadata admission checks, not native rule execution.
