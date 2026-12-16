# Private independent VPACC Python candidate

Handwritten solely from the frozen 2026-12-15 source-only packet and identity /
admission clarifications. No repository histories, vectors, expected values, prior evaluators,
reviewers, sibling candidates or held histories were inspected. Only the three
approved same-language clock/finite/error primitive files were copied verbatim.
This candidate remains private and unadmitted. Educational reference screening
logic is not commissioned controls or a certification.

Python API: `from vpacc_candidate import evaluate_candidate, Refusal`.
Call `evaluate_candidate(canonical_id, frame, params=None, vpacc_binding=binding)`;
the original DataFrame index is the only clock. Refusals expose `code` and `path`.

JSONL: `.venv/bin/python -m vpacc_candidate < requests.jsonl > results.jsonl`.
The wire entry accepts `ruleId`, `frame`, optional `params`, and `vpaccBinding`.
Valid JSON numeric lexemes remain private token objects until their owned phase.

Run local source-derived experiments with `.venv/bin/python experiments.py`.
These are developer regression checks, not independent conformance evidence.
First-run failures and final check results are preserved in `verification/`.

Freeze provenance, copied primitive pins, dependency versions, and every authored
candidate/configuration file are recorded in `FREEZE.json`. Runtime files and
bytecode caches are not candidate inputs. No post-freeze source edits are allowed
without a separately identified overlay.
