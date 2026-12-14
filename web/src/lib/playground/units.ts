import type { Role } from "./types";
/** Conversion only, never predicates. Absolute and difference temperature units differ. */
export function unitsFor(role: Role): string[] {
  if (role.unit === "°C" || role.unit === "degC")
    return [role.unit, "°F", "K (absolute)"];
  if (role.unit === "K") return ["K", "°F difference"];
  if (role.unit === "Pa") return ["Pa", "kPa"];
  if (role.unit === "m³/s" || role.unit === "m3/s") return [role.unit, "L/s"];
  if (role.unit === "%") return ["%", "fraction"];
  return [role.unit];
}
export function toSi(value: number, from: string, role: Role): number {
  if (!unitsFor(role).includes(from))
    throw new Error(
      `Unit ${from} is incompatible with ${role.name} (${role.unit}).`,
    );
  if (from === "°F") return (value - 32) * (5 / 9);
  if (from === "K (absolute)") return value - 273.15;
  if (from === "°F difference") return value * (5 / 9);
  if (from === "kPa") return value * 1000;
  if (from === "L/s") return value / 1000;
  if (from === "fraction") return value * 100;
  return value;
}
