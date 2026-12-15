import { readFileSync } from "node:fs";
import { literalCsv } from "../src/lib/economizer/examples";
export const cards = Array.from({ length: 6 }, (_, index) =>
  JSON.parse(
    readFileSync(
      `src/data/generated/rule-openfdd.econ-${index + 1}.json`,
      "utf8",
    ),
  ),
);
export function cohort(
  card: (typeof cards)[number],
  count: number,
  pattern = "constant",
) {
  const vector = card.economizerVectors.find(
    (item: { case: { id: string } }) => item.case.id === card.workedExample,
  );
  const rows = Array.from({ length: count }, (_, index) => {
    const row = {
      ...vector.input[0],
      timestamp_utc: new Date(
        Date.UTC(2026, 0, 1) + index * 300000,
      ).toISOString(),
    };
    if (card.id === "openfdd.econ-2")
      row.outdoor_air_intake_damper_position_command =
        pattern === "alternating" ? (index % 2 ? "43" : "41") : "43";
    return row;
  });
  return {
    ruleId: card.id,
    csv: literalCsv(rows),
    weatherCsv:
      vector.weather === undefined ? undefined : literalCsv(vector.weather),
    bindingJson: JSON.stringify(vector.case.economizerBinding),
    paramsJson: JSON.stringify({
      ...vector.case.params,
      confirmationSeconds: 0,
      pollSeconds: 300,
    }),
  };
}
