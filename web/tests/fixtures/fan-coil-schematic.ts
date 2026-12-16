import { createApp, h } from "vue";
import RuleMeasurementContext from "../../src/components/RuleMeasurementContext.vue";
import type { Rule } from "../../src/lib/content";
import "../../src/styles/theme.scss";
import "../../src/styles/layout.scss";
import fc01 from "../../src/data/generated/rule-g36.fcu.fc01.json";
import fc02 from "../../src/data/generated/rule-g36.fcu.fc02.json";
import fc03 from "../../src/data/generated/rule-g36.fcu.fc03.json";
import fc04 from "../../src/data/generated/rule-g36.fcu.fc04.json";
import fc05 from "../../src/data/generated/rule-g36.fcu.fc05.json";
const query = new URLSearchParams(location.search);
const cards: Record<string, unknown> = { fc01, fc02, fc03, fc04, fc05 };
const rule = (cards[query.get("rule") || "fc01"] || fc01) as Rule;
document.documentElement.dataset.aceTheme = query.get("theme") || "dark";
createApp({
  render: () =>
    h("article", { class: "content" }, [
      h("h1", rule.title),
      h(RuleMeasurementContext, { rule, highlighted: "" }),
    ]),
}).mount("#app");
