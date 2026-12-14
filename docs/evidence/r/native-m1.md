# Native R M1 draft verification

On 2026-12-14 the isolated `openbuildinganalytics` 0.1.0 draft passed all 71
existing independent hand cases on Linux ARM64 R 4.6.2 and previous minor R
4.5.3. Each runtime produced `R CMD check --no-manual --no-vignettes` Status: OK
with no errors, warnings or notes. Eight testthat tests passed 19 assertions
without warnings or skips; lintr found no lints. Packaged cards match their
source bytes.

An additional read-only comparison found exact Python/R parity for raw,
confirmed, summary, all diagnostics and full synthetic-event timelines on all
71 cases. This comparison did not author or update any expected output. Both R
reports validate the shared schema and match the Python-defined per-language
corpus digest. The initial flat-string path sort was corrected to path component
sorting before final receipt validation.

Only original FC01, FC04 and sensor flatline are implemented. The other 13 G36
conditions, state classifier and independent-window primitive corpus are outside
this R0/R1 draft. No generic AST interpreter or other-language rule wrapper is
used. The public result is a data frame with owned summary, diagnostic and
timeline attributes; no public streaming or allocation/performance claim is made.

Only new `oba-r-*` containers/images were used, with explicit CPU, memory and pid
caps and copied contexts; execution containers had no network. No unrelated
Podman resource was inspected, stopped or changed. Runtime digests, actual
dependency versions and local derived-image IDs appear in the JSON receipt.
The container wrapper is syntax-checked; equivalent explicit commands, rather
than a full second invocation of its dependency build, produced these receipts.

Code is MIT; packaged original prose is CC BY 4.0. Notices retain source links
and Open-FDD MIT attribution. The guessed contact address was removed; the
reserved `maintainer@example.invalid` is visibly a check-only placeholder.
Public Git identity does not establish maintainer consent. No shared source,
CI workflow, canonical report, registry publication or maintainer outreach was
changed. Both execution containers were removed after collecting the evidence;
only the task's reusable image caches remain.
