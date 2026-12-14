# R M1 admission proposal

Both actual isolated container-wrapper runs passed: R 4.6.2 current and R 4.5.3
previous minor each passed 71 original hand cases,19 testthat assertions, lintr,
card drift and clean R CMD check (no manual/vignettes). Runtime versions are
asserted inside the pinned containers. Both wrappers removed only their own
execution containers; build image caches remain.

Only FC01, FC04 and flatline gain R implementation metadata. Their revisions are
8,8,6; all other parsed card fields and all 3015 vector artifacts are unchanged.
Two of fifteen G36 conditions are implemented in R: thirteen remain unimplemented.
The original copied receipt's off-by-one prose was corrected explicitly.

The current report alone is proposed as conformance/results/r.json. Both reports
validate the shared schema and current per-language digest. Each independently
produces exactly 3 verified R matrix cells; the other 13 remain not implemented.
The previous-minor report is separate evidence, never another canonical input.
Prior Python/Rust/SQL reports intentionally become stale after the card revisions;
the parent must refresh them before global all-implemented-cell acceptance.

The proposed CI adds two ARM64 jobs with immutable runtime digests. Both upload
check evidence; only current r.json feeds the dependent conformance job. Its
condition admits successful or legitimately skipped R jobs, and blocks failed
or cancelled R jobs. This avoids skip deadlocks while withholding false success.
Actual GitHub execution is pending; only the real local wrappers were executed.

No R2, classifier, independent-window stage, public streaming API, registry
publication or maintainer consent is claimed. The reserved check-only contact
placeholder remains pending an owner choice. No shared source or CI was changed.
