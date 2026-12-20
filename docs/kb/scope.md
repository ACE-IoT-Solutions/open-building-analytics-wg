# Knowledge-graph scope and acceptance gates

The first user outcome is: “For this AHU and its points, which economizer checks can I run,
what else would I need, and why would I choose one alternative?”

This is educational reference screening logic, not commissioned controls. Applicability means
the declared inputs satisfy a rule's requirements. It does not establish sensor accuracy,
placement, sequence suitability or a root cause.

## In scope

- Classify rules by observed fault concept, decision method, timing and source.
- Describe required/optional/alternative point inputs and non-point inputs separately.
- Match points to requirements per equipment instance, including subclass relationships.
- Explain missing points, required configuration and useful additions to an existing selection.
- Compare source-specific alternatives using factual attributes and transparent sort keys.
- Export explicit rule/role bindings for existing native runners.
- Compile typed authored data into RDF and portal data, and validate it offline.

## Outside this workstream

- Root-cause probability or ranking, alarm routing and maintenance scheduling.
- Automatic threshold tuning, automatic commissioning or control commands.
- General-purpose Brick editing or universal site-model validation.
- Hosted site-model/time-series ingestion or analytics on users' selections.
- Replacing existing numerical rule implementations with ontology reasoning.

## Delivery order

1. **KG0:** document prior art, scope and owner decisions.
2. **KG1:** pin the full ontology and review all current roles. Record gaps, input kinds,
   equipment context and proposed names. A known class name is not an approved binding.
3. **KG1R pilot:** after domain approval, migrate only `g36.mzvav`, preserving numerical
   values and verdicts and renewing every previously verified implementation cell.
4. **K1:** deliver the mixing/economizer concept slice, native applicability and the portal
   selector/comparison. Stop before catalog-wide classification to review that outcome.
5. **K2/K3:** extend coverage, graph exploration, imports and publication as specified in
   [the workplan](../plans/06-rule-knowledge-graph.md).

The workplan's KG1 domain sign-off and KG1R pilot review are explicit gates. No current
role, vector, expected value or implementation identifier changes during foundation review.
Owner decisions are recorded in [the roadmap](../plans/README.md#knowledge-graph-decisions).
Unanswered decisions remain pending; elapsed time is not approval.

## Requirement semantics to preserve

Two AHUs' points cannot be pooled to make either AHU runnable. Sensor, command, status and
setpoint are different kinds even when they describe the same physical quantity. A configured
design flow does not satisfy an effective active minimum flow setpoint. A derived state or
cohort statistic needs an explicit derivation and inputs; it is not a physical sensor.

When class and equipment context do not identify one input unambiguously, report the
ambiguity rather than choosing a point silently. A non-point missing value needs configuration
or a supported derivation. Catalogued rules never become executable by satisfying inputs alone.
Implementation availability and conformance are separate from semantic input satisfaction.

## Verification and reporting

Use ordinary schemas, lint, types, unit tests and hand-derived applicability fixtures.
Report completed packages and outstanding acceptance criteria directly in the workplan.
Do not create a new evidence-packet system. Existing scientific receipts remain immutable;
matching cached conformance can be reused under the current provenance rules.
Publication, namespace registration and external outreach require their own authorization.
