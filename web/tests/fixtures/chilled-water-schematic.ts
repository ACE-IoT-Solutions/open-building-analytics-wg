import { createApp, h } from "vue";
import RuleMeasurementContext from "../../src/components/RuleMeasurementContext.vue";
import registeredCardText from "../../../rules/openfdd/chw-1/card.yaml?raw";
import ChilledWaterDefinition from "../../src/components/ChilledWaterDefinition.vue";
import proposal from "../../../docs/evidence/chw1-public-facade-development-20261216/roles-amended.json";
import "../../src/styles/theme.scss";
import "../../src/styles/layout.scss";
const query = new URLSearchParams(location.search);
const registered = query.get("registered") === "true";
const registeredCard = JSON.parse(registeredCardText);
const sourceUnits = query.get("units") === "source";
const roles = proposal.roles.map((role) => ({
  name: role.canonicalRole,
  unit: sourceUnits ? role.sourceUnit : role.canonicalUnit,
}));
document.documentElement.dataset.aceTheme = query.get("theme") || "dark";
createApp({
  render: () =>
    h("article", { class: "content" }, [
      h(
        "h1",
        registered
          ? "Registered chilled-water card"
          : "Unregistered chilled-water proposal diagram",
      ),
      registered
        ? h(RuleMeasurementContext, { rule: registeredCard, highlighted: "" })
        : h(ChilledWaterDefinition, {
            roles,
            unitContext: sourceUnits ? "source-units-v1" : "canonical-si-v1",
            textAlternative:
              "Synthetic fixture: supply and return temperatures share one explicitly declared analysis boundary; no installed plant is asserted.",
          }),
    ]),
}).mount("#app");
