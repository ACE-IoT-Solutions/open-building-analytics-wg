import type { AparBinding, RuleInput } from "../lib/runtime";

type Batch = {
  run(
    id: string,
    params: Record<string, number>,
    binding?: AparBinding,
  ): unknown;
  free(): void;
};
type CreateBatch = (
  id: string,
  timestamps: Float64Array,
  columns: Record<string, Float64Array>,
  equipmentIds?: string[],
) => Batch;

function equalValues(a: Float64Array, b: Float64Array): boolean {
  return a.length === b.length && a.every((value, i) => Object.is(value, b[i]));
}
function equalStrings(a: string[], b: string[]): boolean {
  if (a.length !== b.length) return false;
  for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
  return true;
}
function stringArray(value: unknown): value is string[] {
  if (!Array.isArray(value)) return false;
  for (let i = 0; i < value.length; i++)
    if (typeof value[i] !== "string") return false;
  return true;
}

/** Transport reuse only: every request still invokes the native rule. */
export class AparTransportCache {
  private clock?: { tokens: string[]; timestamps: Float64Array };
  private prepared?: {
    batch: Batch;
    timestamps: Float64Array;
    columns: Record<string, Float64Array>;
    names: string[];
    equipmentIds?: string[];
  };

  constructor(
    private createBatch: CreateBatch,
    private convertUtc: (tokens: string[]) => Float64Array,
  ) {}

  run(
    id: string,
    input: RuleInput,
    params: Record<string, number>,
    binding?: AparBinding,
  ): unknown {
    // Check containers on every request, including potential cache hits.
    if (!(input.timestamps instanceof Float64Array))
      throw new Error("APAR timestamps must be a Float64Array");
    if (
      !input.columns ||
      typeof input.columns !== "object" ||
      Array.isArray(input.columns) ||
      ArrayBuffer.isView(input.columns)
    )
      throw new Error("APAR columns must be an object of Float64Array values");
    const names = Object.keys(input.columns);
    for (const name of names)
      if (!(input.columns[name] instanceof Float64Array))
        throw new Error(`APAR column ${name} must be a Float64Array`);
    if (input.equipmentIds !== undefined && !stringArray(input.equipmentIds))
      throw new Error("APAR equipment IDs must be a string array");

    let timestamps = input.timestamps;
    if (input.timestampsUtc !== undefined) {
      if (!stringArray(input.timestampsUtc))
        throw new Error("APAR UTC timestamps must be a string array");
      // Compare original tokens before conversion or prepared-batch lookup.
      // Distinct nanosecond tokens must pass native clock validation again.
      if (
        !this.clock ||
        !equalStrings(input.timestampsUtc, this.clock.tokens)
      ) {
        const converted = this.convertUtc(input.timestampsUtc);
        this.clock = {
          tokens: input.timestampsUtc.slice(),
          timestamps: converted.slice(),
        };
      }
      timestamps = this.clock.timestamps;
    }

    const old = this.prepared;
    const sameEquipment =
      old &&
      (input.equipmentIds === undefined
        ? old.equipmentIds === undefined
        : old.equipmentIds !== undefined &&
          equalStrings(input.equipmentIds, old.equipmentIds));
    if (
      !old ||
      !sameEquipment ||
      !equalValues(timestamps, old.timestamps) ||
      !equalStrings(names, old.names) ||
      !names.every((name) =>
        equalValues(input.columns[name]!, old.columns[name]!),
      )
    ) {
      // Detach snapshots from caller-owned buffers and free the replaced handle.
      const columns = Object.fromEntries(
        names.map((name) => [name, input.columns[name]!.slice()]),
      );
      const snapshot = timestamps.slice();
      const equipmentIds = input.equipmentIds?.slice();
      const batch = this.createBatch(id, snapshot, columns, equipmentIds);
      old?.batch.free();
      this.prepared = {
        batch,
        timestamps: snapshot,
        columns,
        names: names.slice(),
        equipmentIds,
      };
    }
    return this.prepared!.batch.run(id, params, binding);
  }

  runRetained(
    id: string,
    params: Record<string, number>,
    binding?: AparBinding,
  ): unknown {
    if (!this.prepared) throw new Error("No prepared APAR input");
    return this.prepared.batch.run(id, params, binding);
  }
}
