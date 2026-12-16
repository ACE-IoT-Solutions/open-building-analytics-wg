import { vpaccCards } from "./vpacc-native-fixtures";
/** Input transport cohort; no expected fault computation. */
export function vpaccCohort(card: (typeof vpaccCards)[number], count: number) {
  const vector = card.vectors.find(
    (item: { case: { id: string } }) => item.case.id === card.workedExample,
  );
  const columns: Record<string, unknown[]> = {};
  const sample = vector.input.at(-1) as Record<string, string>;
  const occupied = vector.case.vpaccBinding.roles.occupied.column;
  for (const key of Object.keys(sample)) {
    if (key === "timestamp_utc" || key === "equipment_id") continue;
    columns[key] = Array.from({ length: count }, () =>
      key === occupied ? true : Number(sample[key]),
    );
  }
  const frame = {
    timestamps: Array.from({ length: count }, (_, index) =>
      new Date(index * 60000).toISOString(),
    ),
    equipment_ids: Array(count).fill(sample.equipment_id),
    columns,
  };
  return {
    ruleId: card.id,
    frame,
    binding: vector.case.vpaccBinding,
    params: vector.case.params,
  };
}
