import type { RuleInput } from "./runtime";

function strings(value: unknown): value is string[] {
  if (!Array.isArray(value)) return false;
  for (let i = 0; i < value.length; i++)
    if (typeof value[i] !== "string") return false;
  return true;
}
function sameStrings(
  a: string[] | undefined,
  b: string[] | undefined,
): boolean {
  if (a === undefined || b === undefined) return a === b;
  if (a.length !== b.length) return false;
  for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
  return true;
}
function valid(input: RuleInput): boolean {
  return (
    input !== null &&
    typeof input === "object" &&
    input.timestamps instanceof Float64Array &&
    input.columns !== null &&
    typeof input.columns === "object" &&
    !Array.isArray(input.columns) &&
    !ArrayBuffer.isView(input.columns) &&
    Object.values(input.columns).every(
      (value) => value instanceof Float64Array,
    ) &&
    (input.timestampsUtc === undefined || strings(input.timestampsUtc)) &&
    (input.equipmentIds === undefined || strings(input.equipmentIds))
  );
}
function sameValues(a: Float64Array, b: Float64Array): boolean {
  return a.length === b.length && a.every((value, i) => Object.is(value, b[i]));
}

/** Invalid containers take the full native path rather than preempting its guards. */
export function snapshotAparInput(input: RuleInput): RuleInput | undefined {
  if (!valid(input)) return undefined;
  return {
    timestamps: input.timestamps.slice(),
    columns: Object.fromEntries(
      Object.entries(input.columns).map(([name, values]) => [
        name,
        values.slice(),
      ]),
    ),
    ...(input.timestampsUtc === undefined
      ? {}
      : { timestampsUtc: input.timestampsUtc.slice() }),
    ...(input.equipmentIds === undefined
      ? {}
      : { equipmentIds: input.equipmentIds.slice() }),
  };
}
export function sameAparInput(input: RuleInput, snapshot: RuleInput): boolean {
  if (!valid(input)) return false;
  const names = Object.keys(input.columns);
  return (
    sameValues(input.timestamps, snapshot.timestamps) &&
    sameStrings(input.timestampsUtc, snapshot.timestampsUtc) &&
    sameStrings(input.equipmentIds, snapshot.equipmentIds) &&
    sameStrings(names, Object.keys(snapshot.columns)) &&
    names.every((name) =>
      sameValues(input.columns[name]!, snapshot.columns[name]!),
    )
  );
}
