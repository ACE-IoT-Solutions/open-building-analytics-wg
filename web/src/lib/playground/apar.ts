/** Explicit APAR binding-to-column transport only; classification stays native. */
import type { AparBinding } from "../runtime";
import type { Job, Profile, Role } from "./types";
export function aparBinding(job: Job): AparBinding {
  let binding: unknown;
  try {
    binding = JSON.parse(job.aparBindingText || "null");
  } catch {
    throw new Error("APAR requires a valid qualified binding JSON object.");
  }
  if (!binding || typeof binding !== "object" || Array.isArray(binding))
    throw new Error(
      "Supply the qualified APAR equipment/context binding explicitly.",
    );
  return binding as AparBinding;
}
export function jobProfile(profile: Profile, job: Job): Profile {
  if (!profile.aparPolicyId) return profile;
  const binding = aparBinding(job),
    roles = new Map<string, Role>();
  for (const role of profile.roles) {
    if (
      ![
        "ahu_occupied_operation_status",
        "apar_operating_mode",
        "effective_minimum_mixing_command_position",
      ].includes(role.name)
    )
      roles.set(role.name, role);
  }
  const add = (name: unknown, unit: string) => {
    if (typeof name !== "string" || !name)
      throw new Error(
        "Every APAR context source must name an explicit column binding.",
      );
    const previous = roles.get(name);
    if (previous && previous.unit !== unit)
      throw new Error(`Conflicting APAR units for ${name}.`);
    roles.set(name, { name, unit, quantityKind: "dimensionless" });
  };
  const minimum = (endpoint: unknown) => {
    if (endpoint && typeof endpoint === "object" && "column" in endpoint)
      add(endpoint.column, "%");
  };
  add(binding.occupancyColumn, "1");
  if (!binding.mode)
    throw new Error("Supply the qualified APAR context source.");
  if (binding.mode.kind === "supplied") add(binding.mode.column, "1");
  else if (binding.mode.kind === "derived") {
    for (const name of [
      binding.mode.heatingColumn,
      binding.mode.coolingColumn,
      binding.mode.mixingColumn,
    ])
      add(name, "%");
    minimum(binding.mode.minimumMixingCommand);
  }
  if (binding.commands) {
    for (const name of [
      binding.commands.heatingColumn,
      binding.commands.coolingColumn,
      binding.commands.mixingColumn,
    ])
      if (name !== undefined) add(name, "%");
    minimum(binding.commands.minimumMixingCommand);
  }
  return { ...profile, roles: [...roles.values()] };
}
