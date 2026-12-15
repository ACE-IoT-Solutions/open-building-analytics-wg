# Adopted interpretation and priority

The source prose files preserve their original proposal wording. Their requested choices
are now approved for this fixed profile; do not treat those historical questions as
unresolved or make a new algorithm choice. API-ENTRYPOINT.md and this document resolve
the following interface details explicitly.

Canonical IDs are openfdd.econ-1 through openfdd.econ-6. The canonical private entry point
and the shared Rust frame shape are in API-ENTRYPOINT.md. pollSeconds and
confirmationSeconds are canonical controls; caller confirm_min is forbidden. Fixed-ID
validation precedes params, binding/qualification, history, weather and execution.

ECON-3 and ECON-6 require weatherAssociation even when weather=None. None means an empty
sidecar and does not discard qualified history web observations. Sidecar duplicate and
unsorted clocks are valid; absent variables become null. Other conditions forbid weather
and weatherAssociation. Never fetch weather, use BAS temperature as a web fallback, or
derive dewpoint from relative humidity. Association qualifies the caller-provided whole
sidecar; the evaluator must not infer a site from extra columns or names.

ECON-5 requires the exact preheatCoilBinding shape in PREHEAT-QUALIFICATION.md. Other
conditions forbid it. The explicit relation is necessary even for an empty or false
history. It changes no numerical equation, threshold or default.

Source status/summary projection has no five-percent running-sample floor, quality gate
or physical-health interpretation. Suppressed exact held totals supply common seconds
before source-hour division. Keep the four nullable source NUMERIC summary fields as
exact decimal strings; empty sourceSummary is null. Do not clip counters or percentages.

The exact batch kernel retains its approved microtick domain. No plotting timeline is
part of its return. It must not invent an empty timeline or trailing hold for valid data.
Selected overflow refuses the whole batch with source_execution_error and SQLSTATE22003;
earlier CASE branches must still mask unused arithmetic. No partial outputs are returned.

The source profile and physical/API choices were approved in Root technical integration
review before independent native authoring. No formal standards-body or commissioning
approval is implied. Source/native implementation review and capability admission remain
separate future steps.
