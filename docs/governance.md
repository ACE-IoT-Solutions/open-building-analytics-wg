# Coordination and contribution

ACE IoT Solutions has spearheaded Open Building Analytics and currently coordinates
work in this repository. We welcome individual contributors and would love to work
with other organizations on source review, independent test vectors, native
implementations and teaching material.

Contributions follow ordinary repository maintainer review. We credit each
contributor and organization for the work and review they provide.

## Bring a proposal

Open an [issue](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/issues)
or use the rule-proposal, rule-error or conformance-difference issue forms.
A pull request can also describe the equipment, physical condition, source and existing
variants. Identify what you want to contribute and any known limitations.
The [rule contributor guide](contributing-a-rule.md) gives the concrete authoring,
independent-vector and implementation steps. Small, reviewable contributions are
welcome; a proposal does not need implementations in every language.

Repository maintainers decide whether a change is ready to merge. Review records
identify the reviewer, date and scope, including whether a review was performed
by an agent. Source interpretation, equation review and implementation checks
remain visible as separate evidence. Maintainer merge approval does not substitute
for missing source review or conformance evidence.

## Review states and evidence

The [specification's review contract](../spec/README.md#review-and-versions) defines
card states:

- `draft`: first authored or generated; review remains open.
- `reviewed`: a second named reviewer has checked provenance, equations and
  defaults and independently recomputed the worked example.
- `verified`: the source review is complete and at least two native language
  implementations pass the rule's full conformance cases with current evidence.

A card's review state is distinct from any one language's implementation status
or matrix cell. Record what was actually checked, preserve explicit gaps and
refresh affected reports when their bound sources change. Reviewers and approvals
must be real; an agent review is labeled as such rather than presented as human
or organizational signoff.

## Preserve disagreements and variants

Start a disagreement with the exact source edition or commit, locator, equation,
units, defaults, timing and a small independent example. Keep the unresolved point
in the issue or pull request so another reviewer can inspect it.

Legitimate source or algorithm differences belong in explicitly named variants
with their own assumptions and cross-links. Preserve the pinned witness and
explain the difference instead of silently making one source look like another.
For a demonstrated error, correct the affected artifact, increment its revision
where required and retain the reason and independent evidence in review history.
The [source policy](content-source-policy.md) and contributor guide govern reuse,
original prose, attribution and the handling of restricted source material.

## Work with upstream projects

Open-FDD, the Open Control Library, LBNL Buildings and other cited projects retain
their own identities, licenses and maintainers. A local cross-link is not a
partnership or a claim of equivalent behavior. Report problems in this repository's
cards, bindings or implementations here first, with the pinned source and a
reproducer. Proposals for shared vectors or coordinated upstream changes can be
recorded here for maintainer review. External maintainer outreach remains a
separate pending decision.

## Learning scope

The portal focuses on lessons, inspectable rules and local native examples.
Learner quizzes, results, receivers and learning analytics are deferred by the
owner's current direction. The existing static question bank remains an unused
draft review artifact; it is not a learner-facing feature or a results service.
