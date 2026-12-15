import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { renderNotes } from "../../scripts/render-notes.mjs";

function annotations(html: string): string[] {
  return [
    ...html.matchAll(
      /<annotation encoding="application\/x-tex">([\s\S]*?)<\/annotation>/g,
    ),
  ].map((match) =>
    match[1]
      .replace(/&lt;/g, "<")
      .replace(/&gt;/g, ">")
      .replace(/&quot;/g, '"')
      .replace(/&#x27;/g, "'")
      .replace(/&amp;/g, "&"),
  );
}

for (let index = 1; index <= 6; index++) {
  test(`ECON-${index} visibly renders the actual equation and every symbol`, () => {
    const rule = JSON.parse(
      readFileSync(
        new URL(
          `../src/data/generated/rule-openfdd.econ-${index}.json`,
          import.meta.url,
        ),
        "utf8",
      ),
    );
    assert.equal(rule.logic.kind, "procedural");
    assert.ok(rule.math.symbols.length >= 5);
    assert.ok(rule.math.latex.includes("c(t)="));
    assert.ok(rule.math.latex.includes("\\land"));
    assert.ok(!rule.math.latex.includes("source screening procedure"));
    assert.ok(!rule.math.latex.includes("\\\\text"));
    assert.deepEqual(annotations(rule.mathHtml), [rule.math.latex]);
    assert.ok(rule.mathHtml.includes('class="katex-html"'));
    assert.ok(!rule.notes.includes("$$"));
    const html = renderNotes(rule.notes);
    const expectedSymbols = rule.math.symbols.map(
      (symbol: { symbol: string }) => symbol.symbol,
    );
    assert.deepEqual(Object.keys(rule.symbolHtml), expectedSymbols);
    for (const symbol of expectedSymbols) {
      assert.deepEqual(annotations(rule.symbolHtml[symbol]), [symbol]);
      assert.ok(rule.symbolHtml[symbol].includes('class="katex-html"'));
    }
    assert.deepEqual(annotations(html), [rule.math.latex, ...expectedSymbols]);
    assert.deepEqual(annotations(rule.notesHtml), annotations(html));
    assert.ok(annotations(html).every((text) => text.trim().length > 0));
    const symbolTable = html.match(/<table>([\s\S]*?)<\/table>/)?.[1];
    assert.ok(symbolTable);
    const rows = [...symbolTable.matchAll(/<tr>([\s\S]*?)<\/tr>/g)];
    assert.equal(rows.length, expectedSymbols.length + 1);
    for (const row of rows)
      assert.equal([...row[1].matchAll(/<(?:th|td)(?:\s|>)/g)].length, 3);
    assert.ok(
      rule.notes.includes("row predicate after the pinned native SQL gates"),
    );
    assert.ok(rule.notes.includes("not a canonical timing equation"));
    const visibleHtml = html.replace(
      /<annotation[^>]*>[\s\S]*?<\/annotation>/g,
      "",
    );
    assert.ok(!visibleHtml.includes("\\lvert"));
    assert.ok(!visibleHtml.includes("\\Delta"));
  });
}

test("ECON-4 presents its row threshold and ECON-5 preserves the equal-target hole", () => {
  const rule = (index: number) =>
    JSON.parse(
      readFileSync(
        new URL(
          `../src/data/generated/rule-openfdd.econ-${index}.json`,
          import.meta.url,
        ),
        "utf8",
      ),
    );
  const four = rule(4);
  assert.ok(four.math.latex.includes("\\begin{cases}"));
  assert.ok(four.math.latex.includes("\\operatorname{NULLIF}"));
  assert.ok(four.math.latex.includes("m(t)=0"));
  assert.ok(
    four.notes.includes(
      "A NULL comparison threshold does not suppress selected arithmetic",
    ),
  );
  assert.ok(
    four.math.symbols.some(
      (s: { symbol: string; economizerOperand?: string; parameter?: string }) =>
        s.symbol === "f_{min}(t)" &&
        s.economizerOperand === "minimum-outdoor-air-threshold" &&
        !s.parameter,
    ),
  );
  const five = rule(5);
  assert.ok(five.math.latex.includes("T_{oa}(t)>T_{sp}(t)"));
  assert.ok(five.math.latex.includes("T_{oa}(t)<T_{sp}(t)"));
  assert.ok(five.math.latex.includes("\\operatorname{COALESCE}(h(t),0)"));
  assert.ok(
    five.notes.includes(
      "Equal outdoor temperature and target make both branches false",
    ),
  );
  assert.ok(five.notes.includes("same coil"));
});
