# Source-only R17 metadata guard and config documentation correction

Actual canonical AIRCx R cards remain NIM and the shared schema is unchanged.
scripts/aircx_metadata.py now admits only the exact reviewed R native API path
for active R capability; other unavailable languages retain their restrictions.
New admission test support verifies exact frozen proposal/preimage hashes,
R-value-only lexical spans and full unchanged outside bytes. It accepts only the
exact NIM preimage or reviewed active postimage. The new tests cover all17 cards,
implemented/verified exact/wrong paths, NIM non-null path and three other-language
refusals. They are authored, not executed at this checkpoint.

The config-only JSON API now documents that frame is not accepted. Actual
Roxygen changed only oba_validate_aircx_config_json.Rd; actual sync/check refreshed
only the aircx-api.R source hash in provenance, with all415 function hashes exact.
This is a documentation correction; runtime expressions and public guards are
unchanged. Complete real generation logs are preserved. Ruff check passes the
three touched Python files; the two new files pass format. The existing metadata
file's baseline formatting would change more than the one authorized path line,
so that unrelated formatting was not applied.

The independent lexical proposal review now passes all17 raw prefix/suffix and
semantic projections; the original337 formatting failure remains preserved.
Its review/checker/receipt are copied verbatim under _generated/config-doc-generation.
The shared schema inverse helper belongs to the schedule peer; no overlapping
schema/helper edits occur here. No build/install, public454 or metadata admission
occurred. Root's joint CHW authority recut remains the package prerequisite.
