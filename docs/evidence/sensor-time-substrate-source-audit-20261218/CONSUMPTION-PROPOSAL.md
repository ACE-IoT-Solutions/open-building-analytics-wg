# Unlinked Source-compatible duration consumption

The proposed total_seconds primitive is not imported by the native package and
has not executed. It consumes exactly one-dimensional int64 timedelta storage
with explicit s/ms/us/ns unit, preserving the Source floor/residual operations,
array-wide large-tick branch, bounded two-direction nextafter guards and final
NaT masking. No NumPy error-policy or host setting changes occur.

After source review, compare it only with the frozen Source80 e60306ba hand and
immutable actual Source buffers/bits at
/tmp/oba-sensor-duration-components-first-20261218/source. The native direct
library's separately recorded19 finite differences remain evidence, not an
expected to fit away. No Source method or124 detector repetition is requested.
Capture each complete primitive output before comparison; raw NaN bits remain
recorded with the worksheet's NaN-property expectation.

If independently accepted, integration would add a narrow wrapper that obtains
the actual TimedeltaArray's unit/int64 storage and returns a Series with its
original index/name. Call it only at evidence.holds, evidence.confirm and
sv_spike.masks. Keep original datetime subtraction, ordering, NaT ownership,
positive/3600s caps, silence cap and source error priority unchanged. This helper
does not repair or widen preceding datetime-subtraction overflow behavior.

Do not replace timeline.seconds: its original epoch ns castf64/divide order is
separately pinned. Do not replace weather integer-array difference/division.
Scalar Timedelta/Timestamp APIs and unrelated schedule/WX1 code remain outside
this primitive's scope. Any new code/source index or scientific regression epoch
must be explicit; current124 remains only its observed source/runtime evidence.
