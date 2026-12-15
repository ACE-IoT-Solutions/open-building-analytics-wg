# Supplemental literal expansion custody

Hand commit c06fac9b froze all12 inputs/full rich outcomes/derivations BEFORE
materialize.py was authored or executed. Its decoder copies explicit values and
repeats only. It never reads calibration to calculate any error/score/sum/branch,
threshold, crossing, peak, count or summary. Structural poison is copied verbatim.

Focused checks validate actual result schemas, aligned arrays, IEEE zero signs,
byte-exact re-expansion and all160 original rich73 manifest pins. These are custody
and shape checks; fresh independent source/arithmetic review supplies conformance.

First focused pyrefly run found two tooling-only type errors: jsonschema's runtime
concrete Draft202012Validator is exposed by stubs as a Protocol (bad-instantiation),
and the mixed poison/normal frame union caused inferred list.values misuse. The
runtime validator factory now explicitly casts that external stub to Any and the
frame has dict[str, Any] annotation. No hand or expanded input/expected was edited.
Second pyrefly run:0errors. Ruff pass;359 existing metadata tests pass in2.91s.

Expanded JSONs are generated literal artifacts exempt from authored500line limit.
Every hand JSON remains under500lines, as do both small authored tooling modules.
No native evaluator/candidate/capability promotion is introduced.
