import type {
  AparBinding,
  EngineRequest,
  EngineResponse,
  RuleInput,
  RuleOutput,
} from "./runtime";
import { sameAparInput, snapshotAparInput } from "./apar-input-snapshot";

type Send = (
  request: Omit<EngineRequest, "requestId">,
) => Promise<EngineResponse>;

/** Main-thread transport bookkeeping only; the worker evaluates every request. */
export class AparRetainedTransport {
  private generation = 0;
  private disposed = false;
  private retained?: { token: string; input: RuleInput };
  constructor(private send: Send) {}
  clear(): void {
    this.generation++;
    this.retained = undefined;
  }
  dispose(): void {
    this.clear();
    this.disposed = true;
  }

  async run(
    ruleId: string,
    input: RuleInput,
    params: Record<string, number>,
    aparBinding?: AparBinding,
  ): Promise<RuleOutput> {
    if (this.disposed) throw new Error("Engine closed");
    const generation = ++this.generation;
    const prior = this.retained;
    const reuse = prior !== undefined && sameAparInput(input, prior.input);
    const snapshot = reuse ? prior.input : snapshotAparInput(input);
    // Capture small arguments too: retries must not observe later caller mutation.
    const current = structuredClone({ ruleId, params, aparBinding });
    const full: Omit<EngineRequest, "requestId"> = {
      type: "run",
      input: snapshot ?? input,
      ...current,
    };
    if (!reuse) this.retained = undefined;
    let reply = await this.send(
      reuse
        ? { type: "run-retained", inputToken: prior.token, ...current }
        : full,
    );
    if (this.disposed) throw new Error("Engine closed");
    if (reuse && reply.errorCode === "stale_apar_input")
      reply = await this.send(full);
    if (this.disposed) throw new Error("Engine closed");
    if (reply.error) throw new Error(reply.error);
    // Older overlapping acknowledgments cannot replace a newer dataset.
    if (snapshot && reply.inputToken && generation === this.generation)
      this.retained = { input: snapshot, token: reply.inputToken };
    return reply.result as RuleOutput;
  }
}
