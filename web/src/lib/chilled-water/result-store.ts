/** Worker-side retention and bounded projection; no rule evaluation or request parsing. */
import {
  type Envelope,
  type Group,
  type Snapshot,
  type Window,
} from "./protocol";
import { envelope } from "./response";

export class ChilledWaterStoreError extends Error {
  constructor(
    public code: string,
    message: string,
  ) {
    super(message);
  }
}
export class ChilledWaterResultStore {
  private sequence = 0;
  private stored?: {
    snapshot: Snapshot;
    request: string | Uint8Array;
    resultJson: string;
    response: Envelope;
  };
  constructor(private readonly session: string = crypto.randomUUID()) {}
  release() {
    this.stored = undefined;
  }
  private guarded<T>(operation: () => T): T {
    try {
      return operation();
    } catch (error) {
      // A stale or invalid request also releases a newer result.
      this.release();
      throw error;
    }
  }
  retain(request: string | Uint8Array, resultJson: string): Snapshot {
    this.release();
    return this.guarded(() => {
      const response = envelope(resultJson);
      const token = `${this.session}:${++this.sequence}`;
      let snapshot: Snapshot;
      if ("error" in response) {
        snapshot = { token, mode: "refusal", total: 0, error: response.error };
      } else if ("groups" in response) {
        snapshot = { token, mode: "batch", total: response.groups.length };
      } else {
        snapshot = {
          token,
          mode: "bound",
          total: response.aggregate === null ? 0 : 1,
          equipmentId: response.equipmentId,
        };
      }
      this.stored = {
        snapshot,
        request: typeof request === "string" ? request : request.slice(),
        resultJson,
        response,
      };
      return structuredClone(snapshot);
    });
  }
  private selected(token: string) {
    if (!this.stored || this.stored.snapshot.token !== token)
      throw new ChilledWaterStoreError(
        "stale_snapshot",
        "CHW aggregate result was released.",
      );
    return this.stored;
  }
  window(token: string, start: number, count: number): Window {
    return this.guarded(() => {
      const { snapshot, response } = this.selected(token);
      if (
        ![start, count].every(
          (value) =>
            Number.isSafeInteger(value) && value >= 0 && !Object.is(value, -0),
        ) ||
        count > 200
      )
        throw new ChilledWaterStoreError(
          "invalid_window",
          "Use a nonnegative integer window of at most 200 groups.",
        );
      let groups: Group[] = [];
      if ("groups" in response)
        groups = response.groups.slice(start, start + count);
      else if (
        "aggregate" in response &&
        response.aggregate !== null &&
        start === 0 &&
        count > 0
      )
        groups = [
          {
            equipmentId: response.equipmentId,
            sourceEquipmentId: response.aggregate.equipment_id,
            aggregate: response.aggregate,
          },
        ];
      return structuredClone({ ...snapshot, start, groups });
    });
  }
  export(token: string): { request: string | Uint8Array; resultJson: string } {
    return this.guarded(() => {
      const { request, resultJson } = this.selected(token);
      return {
        request: typeof request === "string" ? request : request.slice(),
        resultJson,
      };
    });
  }
}
