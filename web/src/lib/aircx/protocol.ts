import type { AircxCompletedOutput } from "../generated/cards";
export type AircxOutput = AircxCompletedOutput;
export type AircxCollection =
  | "completedRecords"
  | "observationEligibility"
  | "pendingState"
  | "abortedBanks";
export interface AircxSnapshot {
  token: string;
  profileId: string;
  conditionId: string;
  groupId: string;
  equipmentId: string;
  inputCount: number;
  counts: Record<AircxCollection, number>;
  parameterEvidence: AircxOutput["parameterEvidence"];
}
export type AircxRequest =
  | { id: number; type: "boot"; conditionId: string }
  | { id: number; type: "evaluate"; conditionId: string; requestJson: unknown }
  | {
      id: number;
      type: "evaluate-csv";
      conditionId: string;
      bytes: ArrayBuffer;
      clockColumn: string;
      clockKind: "utc" | "micros";
      bindingJson: string;
      parametersJson: string;
    }
  | {
      id: number;
      type: "read";
      token: string;
      collection: AircxCollection;
      index: number;
    }
  | { id: number; type: "export"; token: string }
  | { id: number; type: "clear" };
type WithoutId<T> = T extends unknown ? Omit<T, "id"> : never;
export type AircxCommand = WithoutId<AircxRequest>;
export interface AircxReply {
  id: number;
  result?: unknown;
  error?: { code: string; path: string; message?: string };
}
export const collections: AircxCollection[] = [
  "completedRecords",
  "observationEligibility",
  "pendingState",
  "abortedBanks",
];
