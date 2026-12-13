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
