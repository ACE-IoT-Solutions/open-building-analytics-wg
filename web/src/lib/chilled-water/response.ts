/** Native output shape checks only; requests and scientific quantities are never parsed here. */
import { PROFILE_ID, RULE_ID, type Envelope } from "./protocol";

function object(value: unknown): Record<string, unknown> | undefined {
  return value !== null && typeof value === "object" && !Array.isArray(value)
    ? (value as Record<string, unknown>)
    : undefined;
}
function keys(value: Record<string, unknown>, expected: string) {
  return Object.keys(value).sort().join() === expected;
}
function identity(value: unknown, physical = false): boolean {
  return (
    (!physical && value === null) ||
    (typeof value === "string" &&
      !value.includes("\u0000") &&
      (!physical || value.length > 0))
  );
}
function decimal(value: unknown): boolean {
  // The whole-match check rejects JS $'s allowance for a final line terminator.
  return (
    typeof value === "string" &&
    /^-?[0-9]+(?:\.[0-9]+)?$/u.exec(value)?.[0] === value
  );
}
function aggregate(value: unknown): boolean {
  const row = object(value);
  return Boolean(
    row &&
    keys(
      row,
      "active_hours,covered_hours,equipment_id,fault_hours,fault_pct",
    ) &&
    identity(row.equipment_id) &&
    decimal(row.covered_hours) &&
    decimal(row.active_hours) &&
    ["fault_hours", "fault_pct"].every(
      (field) => row[field] === null || decimal(row[field]),
    ),
  );
}
const errorCodes = new Set([
  "profile_unavailable",
  "rule_identity",
  "request_shape",
  "strict_json",
  "request_identity",
  "binding",
  "columns",
  "timestamp",
  "numeric_cell",
  "source_parameters",
  "unit_conversion",
  "source_execution_error",
]);
export function envelope(raw: string): Envelope {
  const value = object(JSON.parse(raw));
  let valid = false;
  if (value?.profileId === PROFILE_ID) {
    if ("error" in value) {
      const error = object(value.error);
      const source = error?.code === "source_execution_error";
      valid = Boolean(
        keys(value, "error,profileId,ruleId") &&
        value.ruleId === RULE_ID &&
        error &&
        keys(
          error,
          source ? "code,message,path,sqlState" : "code,message,path",
        ) &&
        typeof error.code === "string" &&
        errorCodes.has(error.code) &&
        typeof error.path === "string" &&
        typeof error.message === "string" &&
        error.message.length > 0 &&
        (!source || error.sqlState === "22003"),
      );
    } else if ("groups" in value) {
      valid =
        keys(value, "groups,profileId") &&
        Array.isArray(value.groups) &&
        value.groups.every((entry: unknown) => {
          const row = object(entry);
          return Boolean(
            row &&
            keys(row, "aggregate,equipmentId,sourceEquipmentId") &&
            identity(row.equipmentId, true) &&
            identity(row.sourceEquipmentId) &&
            aggregate(row.aggregate) &&
            object(row.aggregate)?.equipment_id === row.sourceEquipmentId,
          );
        });
    } else {
      valid =
        keys(value, "aggregate,equipmentId,profileId") &&
        identity(value.equipmentId, true) &&
        (value.aggregate === null || aggregate(value.aggregate));
    }
  }
  if (!valid) throw new Error("Invalid native CHW aggregate envelope.");
  return value as unknown as Envelope;
}
