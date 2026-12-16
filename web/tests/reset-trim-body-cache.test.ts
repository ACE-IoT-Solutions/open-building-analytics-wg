import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import test from "node:test";
import { compileScript, parse } from "@vue/compiler-sfc";
import ts from "typescript";
import { createRenderer, h, nextTick, type Component, type VNode } from "vue";

// Execute the actual component source through Vue's renderer. The small host
// isolates memo ownership/eviction; browser checks establish DOM/style fidelity.
const source = readFileSync(
  new URL("../src/components/ResetTrimBody.vue", import.meta.url),
  "utf8",
);
const { descriptor } = parse(source);
const script = compileScript(descriptor, { id: "body-cache-test" });
const code = ts.transpileModule(script.content, {
  compilerOptions: { module: ts.ModuleKind.CommonJS },
}).outputText;
const exports: { default?: Component } = {};
new Function("require", "exports", code)(
  createRequire(import.meta.url),
  exports,
);
const Body = exports.default!;
interface Node {
  tag: string;
  text: string;
  parent: Node | null;
  children: Node[];
  props: Record<string, unknown>;
}
const node = (tag: string, text = ""): Node => ({
  tag,
  text,
  parent: null,
  children: [],
  props: {},
});
function host() {
  const renderer = createRenderer<Node, Node>({
    createElement: (tag) => node(tag),
    createText: (text) => node("#text", text),
    createComment: (text) => node("#comment", text),
    parentNode: (n) => n.parent,
    nextSibling: (n) =>
      n.parent?.children[n.parent.children.indexOf(n) + 1] ?? null,
    patchProp: (n, key, _old, value) => {
      n.props[key] = value;
    },
    setText: (n, text) => {
      n.text = text;
    },
    setElementText: (n, text) => {
      n.text = text;
      n.children = [];
    },
    remove: (n) => {
      const index = n.parent?.children.indexOf(n) ?? -1;
      if (index >= 0) n.parent!.children.splice(index, 1);
      n.parent = null;
    },
    insert: (n, parent, anchor) => {
      const previous = n.parent?.children.indexOf(n) ?? -1;
      if (previous >= 0) n.parent!.children.splice(previous, 1);
      const index = anchor ? parent.children.indexOf(anchor) : -1;
      parent.children.splice(index < 0 ? parent.children.length : index, 0, n);
      n.parent = parent;
    },
  });
  return { ...renderer, root: node("root") };
}
function cache(vnode: VNode): VNode[] {
  return (vnode.component as unknown as { renderCache: VNode[] }).renderCache;
}
test("actual renderer owns unique bounded cells and evicts each old page on unmount", async () => {
  const renderer = host();
  const make = (
    start: number,
    count: number,
    active = true,
    summary = false,
  ) => {
    const originals = Array.from({ length: count }, (_, i) => start + i);
    return h(Body, {
      key: `${summary ? "summary" : "timeline"}:${start}`,
      originals,
      active,
      summary,
      cells: originals.map((original) =>
        Array.from(
          { length: summary ? 5 : 9 },
          (_, column) => `${original}:${column}`,
        ),
      ),
    });
  };
  let current = make(0, 200);
  renderer.render(current, renderer.root);
  await nextTick();
  const originalCache = cache(current);
  assert.equal(originalCache.length, 1800);
  assert.equal(new Set(originalCache).size, 1800);
  const first = originalCache[0];
  current = make(0, 200, false);
  renderer.render(current, renderer.root);
  await nextTick();
  assert.equal(cache(current), originalCache);
  assert.equal(cache(current)[0], first);
  assert.ok(
    renderer.root.children[0].children.every(
      (tr) => tr.props["data-native-row"] === undefined,
    ),
  );
  // Every changed column invalidates independently while adjacent cells reuse.
  for (let column = 0; column < 9; column++) {
    current = make(0, 200);
    (current.props!.cells as string[][])[1][column] = `new:${column}`;
    renderer.render(current, renderer.root);
    await nextTick();
    assert.equal(cache(current)[0], first);
    assert.deepEqual(cache(current)[9 + column].memo, [
      1,
      column,
      `new:${column}`,
      false,
    ]);
    assert.equal(
      renderer.root.children[0].children[1].children[column].text,
      `new:${column}`,
    );
  }
  current = make(0, 200, false);
  current.props!.cells = undefined;
  renderer.render(current, renderer.root);
  await nextTick();
  assert.ok(originalCache.every((cell) => cell.memo![2] === ""));
  assert.ok(
    renderer.root.children[0].children.every((tr) =>
      tr.children.every((td) => td.text === ""),
    ),
  );
  current = make(0, 2);
  renderer.render(current, renderer.root);
  await nextTick();
  assert.equal(originalCache.length, 18);
  for (const start of [199, 198, 1999, 2500, 0]) {
    const previous = cache(current);
    current = make(start, start === 2500 ? 0 : Math.min(200, 2000 - start));
    renderer.render(current, renderer.root);
    await nextTick();
    assert.equal(
      previous.length,
      0,
      "old instance must release its complete cache",
    );
    assert.notEqual(cache(current), previous);
    assert.equal(cache(current).length, current.props!.originals.length * 9);
    for (const cell of cache(current)) {
      const element = cell.el as unknown as Node;
      assert.ok(element.parent?.children.includes(element));
      assert.equal(element.text, cell.memo![2]);
    }
  }
  const timelineCache = cache(current);
  current = make(0, 2, true, true);
  renderer.render(current, renderer.root);
  await nextTick();
  assert.equal(timelineCache.length, 0);
  assert.equal(cache(current).length, 10);
  assert.deepEqual(cache(current)[9].memo, [1, 4, "1:4", true]);
  assert.equal(
    renderer.root.children[0].children[1].children[4].children[0].tag,
    "code",
  );
  const summaryCache = cache(current);
  renderer.render(null, renderer.root);
  await nextTick();
  assert.equal(summaryCache.length, 0);
  assert.equal(renderer.root.children.length, 0);
});
