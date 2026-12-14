import type { Rule } from "../generated/cards";
import type { Profile } from "./types";
/** Source metadata capability admission; this does not establish vector verification. */
export function nativeProfiles(cards: Rule[]): Profile[] {
  return cards
    .filter((card) =>
      ["implemented", "verified"].includes(card.implementations.rust.status),
    )
    .map((card) => ({
      id: card.id,
      title: card.title,
      equipment: card.equipment,
      roles: card.roles.required,
      parameters: card.parameters,
    }));
}
