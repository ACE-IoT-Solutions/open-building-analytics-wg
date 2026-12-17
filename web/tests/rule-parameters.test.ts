/** Real-card regression for the parameter responsibility split; no evaluator calls. */
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { createServer } from "vite";
import { h } from "vue";
import { renderToString } from "vue/server-renderer";

test("real card parameter tables retain profile-specific prose, highlights and unit preference", async () => {
  const server = await createServer({
    server: { middlewareMode: true, hmr: false },
    appType: "custom",
    optimizeDeps: { noDiscovery: true, entries: [] },
  });
  try {
    const { default: RuleParameters } = await server.ssrLoadModule(
      "/src/components/RuleParameters.vue",
    );
    for (const [path, prose] of [
      ["openfdd/chw-1", "SI teaching defaults differ from raw source-tuner-v1"],
      ["openfdd/oa-1", "This profile retains the source units declared"],
      ["openfdd/reset-1", "This source profile retains declared tuner units"],
      ["g36.mzvav/fc01", "Evaluation always uses canonical SI values"],
    ]) {
      const original = readFileSync(
        new URL(`../../rules/${path}/card.yaml`, import.meta.url),
        "utf8",
      );
      const rule = JSON.parse(original);
      const before = JSON.stringify(rule);
      for (const imperial of [false, true]) {
        const html = await renderToString(
          h(RuleParameters, {
            rule,
            imperial,
            highlighted: rule.parameters[0].name,
          }),
        );
        assert(html.includes(prose), path);
        assert(html.includes('aria-label="Parameter defaults and bounds"'));
        assert(html.includes('tabindex="0"'));
        assert.equal(
          (html.match(/class="point-highlighted"/g) ?? []).length,
          1,
        );
        for (const parameter of rule.parameters) {
          assert(html.includes(parameter.name), parameter.name);
          assert(html.includes(parameter.defaultSource), parameter.name);
        }
        assert.equal(JSON.stringify(rule), before);
      }
    }
  } finally {
    await server.close();
  }
});
