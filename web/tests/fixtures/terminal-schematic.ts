import { createApp, h } from "vue";
import VpaccDefinition from "../../src/components/VpaccDefinition.vue";
import airflow from "../../src/data/generated/rule-vpacc.airflow.json";
import zone from "../../src/data/generated/rule-vpacc.zone-temperature.json";
import reheat from "../../src/data/generated/rule-vpacc.reheat-differential.json";
import type { Rule } from "../../src/lib/content";
import "../../src/styles/theme.scss";
import "../../src/styles/layout.scss";
const query = new URLSearchParams(location.search);
const cards: Record<string, unknown> = { airflow, zone, reheat };
const rule = (cards[query.get("rule") || "airflow"] || airflow) as Rule;
document.documentElement.dataset.aceTheme = query.get("theme") || "dark";
createApp({
  render: () =>
    h("article", { class: "content" }, [
      h("h1", rule.title),
      h(VpaccDefinition, {
        rule,
        highlighted: rule.figureData.equipment.highlightRoles[0],
      }),
    ]),
}).mount("#app");
