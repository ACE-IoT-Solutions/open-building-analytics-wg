import { createApp, h } from "vue";
import AggregateProfileEvidence from "../../src/components/AggregateProfileEvidence.vue";
import ConformancePage from "../../src/components/ConformancePage.vue";
import UtilityAggregateEvidence from "../../src/components/UtilityAggregateEvidence.vue";
import {
  oaAuthorityId,
  oaOutputId,
  oaProfileId,
  profileLanguages,
} from "../../src/lib/aggregateProfileEvidence";
import "../../src/styles/theme.scss";
import "../../src/styles/layout.scss";
const query = new URLSearchParams(location.search);
document.documentElement.dataset.aceTheme = query.get("theme") || "dark";
const mode = query.get("mode") || "actual";
const rules =
  mode === "missing"
    ? []
    : [
        {
          id: "openfdd.oa-1",
          profiles: {
            [oaProfileId]: {
              authorityId: oaAuthorityId,
              outputContractId: oaOutputId,
              conformanceLevel: 1,
              languages: Object.fromEntries(
                profileLanguages.map((language) => [
                  language,
                  {
                    status: ["python", "rust"].includes(language)
                      ? mode === "failing"
                        ? "failing"
                        : "verified"
                      : "not implemented",
                    casesRequired: 101,
                    casesPassed:
                      ["python", "rust"].includes(language) &&
                      mode !== "failing"
                        ? 101
                        : 0,
                    reason:
                      "Rendering mechanics only; no native conformance claim.",
                    reports: [],
                  },
                ]),
              ),
            },
          },
        },
      ];
createApp({
  render: () =>
    h(
      "main",
      { class: "content" },
      mode === "actual"
        ? [h(ConformancePage)]
        : [
            h("h1", "Profile rendering mechanics fixture"),
            h("p", "This synthetic fixture tests presentation only."),
            h(AggregateProfileEvidence, { rules }),
            h(UtilityAggregateEvidence, { rules: [] }),
          ],
    ),
}).mount("#app");
