import type { Rule } from "../generated/cards";
import type { Profile } from "./types";
/** Source metadata capability admission; this does not establish vector verification. C6 completed windows use their separate explicit-cohort workspace. */
export function nativeProfiles(cards: Rule[]): Profile[] {
  return cards
    .filter(
      (card) =>
        ["implemented", "verified"].includes(
          card.implementations.rust.status,
        ) &&
        !("aircx" in card.pipeline) &&
        !("economizerScreening" in card.pipeline) &&
        !("vpacc" in card.pipeline) &&
        !("scheduleRuntime" in card.pipeline) &&
        !("resetTrim" in card.pipeline) &&
        !("zoneComfort" in card.pipeline),
    )
    .map((card) => ({
      id: card.id,
      title: card.title,
      equipment: card.equipment,
      profileId:
        "profile" in card.pipeline ? card.pipeline.profile.id : undefined,
      aparPolicyId:
        "apar" in card.pipeline ? card.pipeline.apar.policyId : undefined,
      screeningProfileId:
        "sourceScreening" in card.pipeline
          ? card.pipeline.sourceScreening.id
          : undefined,
      roles:
        "profile" in card.pipeline || "sourceScreening" in card.pipeline
          ? [
              ...card.roles.required,
              ...card.roles.optional.map((role) => ({
                ...role,
                optional: true,
              })),
            ]
          : card.roles.required,
      parameters: card.parameters.map((parameter) => {
        if (parameter.default === null)
          throw new Error(
            "Native profiles require commissioned numeric defaults.",
          );
        return {
          ...parameter,
          default: parameter.default,
          min: parameter.min ?? undefined,
          max: parameter.max ?? undefined,
        };
      }),
    }));
}
