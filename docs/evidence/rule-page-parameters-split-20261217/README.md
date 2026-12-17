# Rule page parameter presentation split

RulePage exceeded the authored500-line limit after the qualified CHW workspace
wiring. This extracts its complete parameter heading/prose/table into
RuleParameters.vue with explicit rule, imperial and highlighted inputs. The page
falls from506 to452 lines; the new child has66. Markup/text tokens match exactly
ignoring formatting whitespace. No wrapper element, state, selection, request handling,
worker, workspace lifecycle or scientific branch changed.

One real-card SSR regression covers CHW, OA, reset and canonical parameter prose,
all actual names/default sources, accessible scroll/table, exactly one highlighted
parameter and both display-unit preferences without mutating card data. Existing
CHW lifecycle/output/boundary suites plus that regression pass19/19. Full Vue
TypeScript, scoped ESLint and formatting checks pass. No native evaluation,
browser campaign, build, timing or conformance replay was needed for this
presentation-only extraction.

Original setup used a redundant web/ prefix while already in web; it failed
before mutating source and was corrected. An existing parallel SSR24678 websocket
warning is retained in the passing focused log; no other process was modified.
The first offline extraction comparison removed indentation only and failed on
Prettier line wrapping in three prose paragraphs; the corrected whitespace-only
comparison passes with source/tests unchanged. All receipts and original first
check logs are in _generated.
