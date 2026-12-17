import { createApp, h } from "vue";
import CoolingTowerDefinition from "../../src/components/CoolingTowerDefinition.vue";
import intake from "../../../docs/evidence/cw3-measurement-context-20261217/bindings.json";
import "../../src/styles/theme.scss";
import "../../src/styles/layout.scss";
const query = new URLSearchParams(location.search);
const rule = query.get("rule") || "CW-APR-1";
if (!["CW-APR-1", "CW-FAN-1", "CW-OPT-1"].includes(rule))
  throw new Error("Unknown intake rule");
const source = query.get("units") !== "si-preview";
const bindings = intake.bindings
  .filter(
    (binding) =>
      rule !== "CW-OPT-1" || binding.sourceRole !== "cooling_tower_fan_command",
  )
  .map((binding) => ({
    name: binding.name,
    sourceRole: binding.sourceRole,
    unit: source ? binding.sourceUnit : binding.siPreviewUnit,
  }));
document.documentElement.dataset.aceTheme = query.get("theme") || "dark";
createApp({
  render: () =>
    h("article", { class: "content" }, [
      h("h1", `${rule} source-intake measurement context`),
      h(CoolingTowerDefinition, {
        bindings,
        unitContext: source
          ? "source units"
          : "SI label preview; no executable contract",
        textAlternative:
          "Synthetic source-intake fixture only; station exposure and proof association are not field-validated.",
      }),
    ]),
}).mount("#app");
