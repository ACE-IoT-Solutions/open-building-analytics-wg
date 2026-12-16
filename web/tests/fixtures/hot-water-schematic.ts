import { createApp, h } from "vue";
import RuleMeasurementContext from "../../src/components/RuleMeasurementContext.vue";
import type { Rule } from "../../src/lib/content";
import "../../src/styles/theme.scss";
import "../../src/styles/layout.scss";
import pressure from "../../src/data/generated/rule-aircx.hw.high-loop-pressure.json";
import temperature from "../../src/data/generated/rule-aircx.hw.high-supply-water-temperature.json";
import delta from "../../src/data/generated/rule-aircx.hw.low-water-delta-t.json";
import pressureReset from "../../src/data/generated/rule-aircx.hw.no-loop-pressure-target-reset.json";
import temperatureReset from "../../src/data/generated/rule-aircx.hw.no-supply-water-target-reset.json";
const query = new URLSearchParams(location.search);
const cards: Record<string, unknown> = {
  pressure,
  temperature,
  delta,
  pressureReset,
  temperatureReset,
};
const rule = (cards[query.get("rule") || "pressure"] || pressure) as Rule;
document.documentElement.dataset.aceTheme = query.get("theme") || "dark";
createApp({
  render: () =>
    h("article", { class: "content" }, [
      h("h1", rule.title),
      h(RuleMeasurementContext, { rule, highlighted: "" }),
    ]),
}).mount("#app");
