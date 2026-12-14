import { test } from "node:test";
import assert from "node:assert/strict";
import { renderNotes } from "../../scripts/render-notes.mjs";
test("notes escape raw HTML and reject unsafe links while rendering original prose", () => {
  const html = renderNotes(
    "# Example\n\n<script>alert(1)</script>\n\n[unsafe](javascript:alert(1))\n\n- Check the fan\n\n$x < y$",
  );
  assert.ok(!html.includes("<script>"));
  assert.ok(!html.includes('href="javascript:'));
  assert.ok(html.includes("<h1>Example</h1>"));
  assert.ok(html.includes("Check the fan"));
  assert.ok(html.includes('class="katex"'));
});

test("repository-relative note links resolve from their authored document", () => {
  const html = renderNotes(
    "[audit](../../../docs/evidence/lbnl-sdahu-source-integrity.md)\n\n[external](https://example.com/source)\n\n[unsafe](javascript:alert(1))",
    "https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/blob/main/rules/g36.mzvav/fc02/notes.md",
  );
  assert.ok(
    html.includes(
      'href="https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/blob/main/docs/evidence/lbnl-sdahu-source-integrity.md"',
    ),
  );
  assert.ok(html.includes('href="https://example.com/source"'));
  assert.ok(!html.includes('href="javascript:'));
});

test("authored note tables have bounded keyboard-scrollable regions", () => {
  const html = renderNotes(
    "| Role | Meaning |\n|---|---|\n| long_role_name | Measured input |",
  );
  assert.ok(
    html.includes(
      '<div class="table-scroll" role="region" aria-label="Rule note table" tabindex="0"><table>',
    ),
  );
  assert.ok(html.includes("</table></div>"));
  assert.ok(html.includes("long_role_name"));
});
