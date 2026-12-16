# Pending opacity variant — source and semantic plan, execution HOLD

Base is original0066c1597d300051ed398dc0b129f560a5696813, not a380 or either combined-barrier
experiment. The entire product diff is one scoped SCSS declaration in ResetTrimResults.vue:
`.pending { visibility: hidden; }` becomes `.pending { opacity: 0; }`.
Native root inert, aria-hidden, template, all five focus owners, controls/tuner behavior,
request/evaluation logic, all rows/fields, original callback-entry endpoint, worker and
scientific source stay byte-identical. No detached body, text clearing, cache, new rows,
invented sizing, event guard or source expected value is introduced.

This is explicitly a CSS-property/product-rendering variant, not identical computed styles.
During .pending, the root has opacity0 and its descendants keep their ordinary visibility;
previously opacity was1 and visibility inherited hidden. The class also exists when no
snapshot and not busy, when existing v-show still gives display:none after Clear/refusal or
idle. The same two-property exception applies to those hidden states. Ready has no pending
class, so its intended computed styles and pixels remain exactly unchanged.

The new root opacity forms a stacking/compositing group during pending. It does not remove
actual table layout, and descendant opacity1 cannot paint through an opacity0 ancestor.
This may alter paint/layer work or cost more; no speed claim follows. Current source has no
result descendants with visibility overrides, dialogs escaping inert, positioned overlays,
filters, opacity overrides or competing pending selectors. Scoped .pending matches only the
result root; static descendant input/table/cell selectors remain. Global theme/layout/aircx
and shipped frozen CSS have no cursor, aria-busy or authored inert rules. No busy feedback is
removed: Evaluate keeps its “Evaluating full native batch…” text and the five existing
busy-disabled action buttons remain; tuner edits intentionally stay active.

HTML inert remains responsible for native nofocus, no-pointer activation, ordinary selection/
Find and AT exclusion across the full subtree; root aria-hidden remains. Opacity alone does
not provide those protections. Previously visibility also suppressed drawing/hit testing;
the new version relies on unchanged native inert for interaction while opacity conceals.
All three result inputs still have their original disabled bindings (none), and both scroll
regions still have tabindex0: root inert keeps the five owners out of focus/interaction.
No manual programmatic-focus restoration or changed focus events are proposed. Arbitrary
script can read retained .textContent in both variants; this is not new scientific authority
or a change to their normal user concealment contract.
[HTML inert](https://html.spec.whatwg.org/multipage/interaction.html#inert-subtrees),
[CSS opacity](https://drafts.csswg.org/css-color-4/#transparency),
[CSS visibility](https://drafts.csswg.org/css2/#propdef-visibility).

Prior opacity-with-inert probes did not reduce style invalidation element counts. That is
negative count evidence, not proof of equal wall time on Linux/x86. This design claims no
performance improvement, does not replace the failed acceptance, and authorizes no timing,
build, browser or push. Root will review this exact source/plan before first execution.

## Required focused functional proof after separate authorization

Use frozen0066 baseline distribution and a separately built candidate with actual HTTP
index/main/worker/WASM custody. Preserve the unchanged worker/WASM bytes and source trees;
do not use a380 or newer scientific binaries. Capture every first setup/check failure and
all literal inputs/scripts/tool versions. Existing dist in this worktree is still old0066;
no candidate build or shipping claim has been made.

1. Check ready equality on all six established theme/font/viewport scenarios, including
   desktop,390px and200% text/zoom. Compare complete result root, every row/cell/header/code
   box, actual table/column width and height, scrollWidth/Height/Left/Top, page flow, font/
   line-height/padding, pseudo line boxes and ready screenshots. Ready computed-style
   differences are not allowed. Preserve complete200×9 cells, every summary field, original
   row indexes/page boundaries, fresh token markers and byte-exact full2000 exports.
2. Hold an actual native response only for functional inspection of pending, using the
   existing outside-kernel hold mechanism. This is not a benchmark. Both pending screenshots
   must be blank and pixel-equal; compare all the same actual root/table/row/cell/scroll/
   page geometry while held. Allow only the declared visibility/opacity computed-style
   exception; no dimension/height compensation, clipping or placeholder content.
3. While held, change fonts, text size/zoom and viewport, and apply a scoped font/size style
   mutation. The same real retained table/text stays laid out in both versions, so compare
   natural geometry again, including mixed Unicode/fallback-font equipment labels from
   admitted existing cases. Release to fresh ready and verify the original fields/style/
   pixels/scroll and export. No cached geometry or deferred sizing is allowed.
4. Enumerate exactly the existing range input, two number inputs and two tabindex scroll
   regions. With a valid active tuner outside results, call .focus() on each pending owner:
   both variants must preserve that outside activeElement and emit no result focus/focusin
   event. Real Tab/ShiftTab must skip the inert subtree. Native inert and aria-hidden must
   remain set through the entire pending interval; no temporary descendant escape.
5. Use real pointer coordinates within each visible viewport intersection, not offscreen
   centers. Pending owners must receive no click/input/change activation or hidden page
   navigation; pointer target and wheel/page-chain behavior must match the baseline. Initial
   horizontal scroll and page position must not jump because of opacity or layers.
6. Confirm normal Find/selection and AX concealment. First choose an outcome token found in
   ready result text but absent elsewhere, including raw JSON/editor and worked examples.
   It must not be found while pending. Real drag selection must not obtain hidden outcome
   text. Inspect the actual accessibility tree for absence of result fields/owners while
   pending and full ready restoration. Preserve the original button feedback/action disabled
   states, availability status and active tuner/editor/Clear behavior. Do not equate
   aria-hidden alone with these protections or weaken a native focus/Find mismatch.
7. Exercise initial busy with no old result, rapid coalesced edits/stale replies, both native
   cards, nonzero/empty/end paging, Clear while busy, refusal, route departure/reentry, and
   original raw-text/override/export lifecycle. All data markers must disappear on pending
   and fresh full fields arrive before the unchanged complete-DOM endpoint. No extra native
   evaluation, output cache, source/unit/oracle change or additional hidden logical row.

Use existing functional witnesses/checkers and focused additions; scientific conformance is
inherited only if source and actual worker/WASM bytes match. Do not gratuitously repeat an
unchanged kernel campaign. The proof must state exactly which executions were new versus
inherited. Any pixel, natural geometry, control, focus-event, pointer/Find/selection/AT,
freshness, lifecycle or field/export difference beyond the explicit style exception is HOLD.
Do not repair a mismatch by fake dimensions, delayed endpoints or relaxed assertions.

Only after Root reviews the focused functional result may it consider a separately authorized
performance diagnostic. Original20 actions, all cold samples,2000 input rows, all200×9 field
checks, callback-entry timestamp and budgets remain unchanged. No acceptance/promotion claim
can follow from this preparation or from prior invalidation counts.
