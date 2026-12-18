/** Inspector-only beforeScriptExecution handshake; never repairs a late prelude token. */
import { INSTANCE_PARAMETER, UUID } from "./events";
export interface RealmSession {
  on(method: string, listener: (value: Record<string, unknown>) => void): void;
  send<T = Record<string, unknown>>(
    method: string,
    params?: object,
  ): Promise<T>;
}
interface Script {
  scriptId: string;
  url: string;
  executionContextId: number;
  hash: string;
}
interface Frame {
  callFrameId: string;
  location: { scriptId: string; lineNumber?: number; columnNumber?: number };
  url?: string;
}
export class ScriptRealmHandshake {
  private scripts = new Map<string, Script>();
  private jobs: Promise<void>[] = [];
  private breakpoint?: string;
  private requested = false;
  private handled = false;
  private profilerStarted = false;
  private records: Record<string, unknown>[] = [];
  private errors: string[] = [];
  private acknowledged = false;
  constructor(
    private session: RealmSession,
    private url: string,
    private token: string,
  ) {
    session.on("Debugger.scriptParsed", (event) => {
      if (this.scripts.size >= 64) {
        this.fail("Script metadata bound exceeded");
        return;
      }
      if (
        typeof event.scriptId === "string" &&
        typeof event.url === "string" &&
        typeof event.executionContextId === "number"
      )
        this.scripts.set(event.scriptId, {
          scriptId: event.scriptId,
          url: event.url,
          executionContextId: event.executionContextId,
          hash: String(event.hash ?? ""),
        });
    });
    session.on("Debugger.paused", (event) => {
      if (this.jobs.length >= 8) {
        this.fail("HOLD: script pause bound exceeded; target remains paused");
        return;
      }
      this.jobs.push(this.paused(event));
    });
  }
  private record(stage: string, data: Record<string, unknown> = {}) {
    if (this.records.length >= 64) {
      this.fail("Handshake metadata bound exceeded");
      return;
    }
    this.records.push({ sequence: this.records.length + 1, stage, ...data });
  }
  private fail(message: string) {
    if (this.errors.length < 16) this.errors.push(message);
  }
  async armAndResume(profilerStarted: boolean) {
    this.profilerStarted = profilerStarted;
    if (!profilerStarted)
      throw Error("HOLD: profiler not acknowledged before breakpoint arm");
    const target = new URL(this.url);
    if (
      !/^https?:$/.test(target.protocol) ||
      !/(?:^|\/)unitarySZVAV\.worker[^/]*\.js$/.test(target.pathname) ||
      target.searchParams.getAll(INSTANCE_PARAMETER).length !== 1 ||
      !UUID.test(target.searchParams.get(INSTANCE_PARAMETER)!)
    )
      throw Error("HOLD: unknown actual worker target URL");
    const reply = await this.session.send<{ breakpointId: string }>(
      "Debugger.setInstrumentationBreakpoint",
      { instrumentation: "beforeScriptExecution" },
    );
    if (!reply.breakpointId)
      throw Error("HOLD: no beforeScriptExecution breakpoint acknowledgement");
    this.breakpoint = reply.breakpointId;
    this.record("before-script-breakpoint-armed", {
      breakpointId: this.breakpoint,
      targetUrl: this.url,
    });
    this.requested = true;
    this.record("initial-run-request");
    await this.session.send("Runtime.runIfWaitingForDebugger");
    this.record("initial-run-ack");
  }
  private async paused(event: Record<string, unknown>) {
    try {
      if (this.handled) throw Error("HOLD: unexpected additional script pause");
      this.handled = true;
      const frames = event.callFrames as Frame[] | undefined;
      const frame = Array.isArray(frames) ? frames[0] : undefined;
      const script = frame
        ? this.scripts.get(frame.location?.scriptId)
        : undefined;
      this.record("actual-script-paused", {
        reason: event.reason,
        frameCount: frames?.length ?? 0,
        callFrameId: frame?.callFrameId,
        location: frame?.location,
        script,
      });
      if (
        !this.profilerStarted ||
        !this.requested ||
        !this.breakpoint ||
        event.reason !== "instrumentation" ||
        !frame?.callFrameId ||
        !script ||
        script.url !== this.url
      )
        throw Error(
          "HOLD: unknown/early/bootstrap script pause; no realm token installed",
        );
      const reply = await this.session.send<{
        result: { value?: unknown };
        exceptionDetails?: unknown;
      }>("Debugger.evaluateOnCallFrame", {
        callFrameId: frame.callFrameId,
        returnByValue: true,
        silent: true,
        expression: `(()=>{if(Object.prototype.hasOwnProperty.call(globalThis,"__obaSzvavProfilerReady"))throw Error("Existing profiler token");Object.defineProperty(globalThis,"__obaSzvavProfilerReady",{value:${JSON.stringify(this.token)},configurable:false,writable:false});return Object.getOwnPropertyDescriptor(globalThis,"__obaSzvavProfilerReady").value})()`,
      });
      if (reply.exceptionDetails || reply.result?.value !== this.token)
        throw Error("HOLD: actual script-realm token readback failed");
      this.acknowledged = true;
      this.record("actual-script-realm-token-ack", {
        scriptId: script.scriptId,
        url: script.url,
        executionContextId: script.executionContextId,
        scriptHash: script.hash,
        callFrameId: frame.callFrameId,
        token: reply.result.value,
      });
    } catch (error) {
      this.fail(String(error));
    } finally {
      if (this.breakpoint) {
        try {
          await this.session.send("Debugger.removeBreakpoint", {
            breakpointId: this.breakpoint,
          });
          this.record("before-script-breakpoint-removed");
        } catch (error) {
          this.fail("Breakpoint removal: " + String(error));
        }
      }
      this.record("actual-script-resume-request");
      try {
        await this.session.send("Debugger.resume");
        this.record("actual-script-resume-ack");
      } catch (error) {
        this.fail("Script resume: " + String(error));
      }
    }
  }
  async finish() {
    await Promise.allSettled(this.jobs);
    if (!this.handled)
      this.fail("HOLD: no qualified first actual-script pause");
    return this.snapshot();
  }
  snapshot() {
    return {
      acknowledged: this.acknowledged && this.errors.length === 0,
      errors: [...this.errors],
      records: [...this.records],
      scope:
        "actual qualified worker script realm before first body only; process/bootstrap/import parsing cold CPU unclaimed",
    };
  }
}
