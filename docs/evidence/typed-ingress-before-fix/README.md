# Typed classifier text coercion proposal

The existing contract requires text/Boolean/nonfinite evidence to remain missing
before typed Float64 ingress. A text timestamp is invalid. CSV numeric tokens
are different: a CSV adapter explicitly parses those into numbers first.

Two hand expectations were written before corrective edits and before evaluating
the current functions. `numeric-text-state` expects unknown/missing_input for
both text state cells. `numeric-text-timestamp` expects invalid_timestamp at
/rows/0 with no partial rows. Current Python and DuckDB observations incorrectly
classify states1/2 for both inputs; these observations are retained separately.

Python _scalar delegates to float-coercing finite. SQL classifier_config.finite
also float-coerces and is reused by classify_csv, which currently passes raw text
cells. A strict typed normalizer therefore needs a separate explicit CSV parser
to preserve legitimate numeric CSV inputs. Native Rust Inputs is Vec<f64>; this
representation has no string-valued cell. No Rust runtime behavior is invented.

No project source, normative vector, card or expected file was edited. The JSON
proposal pins pre-fix code/spec and every reproducer, expected and observed file.
