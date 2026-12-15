/** Explicit Source6 binding transport. Full contract validation belongs to native code. */
import type { ScreeningBinding } from "../runtime";
import type { Job } from "./types";
export function screeningBinding(job: Job): ScreeningBinding {
  try {
    return JSON.parse(job.screeningBindingText || "null") as ScreeningBinding;
  } catch {
    throw new Error(
      "invalid_binding at /screeningBinding: supply valid binding JSON.",
    );
  }
}
/** Mapping controls choose columns/units, while this binding determines admitted operands. */
export function mappedScreeningRole(
  binding: ScreeningBinding,
  role: string,
): boolean {
  return Object.prototype.hasOwnProperty.call(binding.sourceRoleColumns, role);
}
