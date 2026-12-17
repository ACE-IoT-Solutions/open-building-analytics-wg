import { createApp, h } from "vue";
import ChilledWaterDefinition from "../../src/components/ChilledWaterDefinition.vue";
import proposal from "../../../docs/evidence/chw1-public-contract-proposal-20261216/roles-proposed.json";
import "../../src/styles/theme.scss";
import "../../src/styles/layout.scss";
const query = new URLSearchParams(location.search);
const sourceUnits = query.get("units") === "source";
const roles = proposal.roles.map((role) => ({
  name: role.canonicalRole,
  unit: sourceUnits ? role.sourceUnit : role.canonicalUnit,
}));
document.documentElement.dataset.aceTheme = query.get("theme") || "dark";
createApp({
  render: () =>
    h("article", { class: "content" }, [
      h("h1", "Unregistered chilled-water proposal diagram"),
      h(ChilledWaterDefinition, {
        roles,
        unitContext: sourceUnits ? "source-units-v1" : "canonical-si-v1",
        textAlternative:
          "Synthetic fixture: supply and return temperatures share one explicitly declared analysis boundary; no installed plant is asserted.",
      }),
    ]),
}).mount("#app");
