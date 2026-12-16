import { readFileSync } from "node:fs";
export const resetTrimCards = ["reset-1", "trim-1"].map((id) =>
  JSON.parse(
    readFileSync(
      new URL(`../src/data/generated/rule-openfdd.${id}.json`, import.meta.url),
      "utf8",
    ),
  ),
);
export const resetTrimCases: {
  ruleId: string;
  caseId: string;
  requestJson: string;
  expected: unknown;
}[] = resetTrimCards.flatMap((card) =>
  card.resetTrimVectors.map(
    (v: {
      case: { case_id: string; expected: unknown };
      requestJson: string;
    }) => ({
      ruleId: card.id,
      caseId: v.case.case_id,
      requestJson: v.requestJson,
      expected: v.case.expected,
    }),
  ),
);
export function resetTrimCohort(ruleId: string, count: number) {
  const request = JSON.parse(
    resetTrimCases.find(
      (v) => v.ruleId === ruleId && v.caseId.endsWith("-fault"),
    )!.requestJson,
  );
  const row = request.history[0];
  request.history = Array.from({ length: count }, (_, index) => ({
    ...row,
    timestamp_utc: new Date(index * 300000).toISOString(),
  }));
  return { ruleId, request };
}
