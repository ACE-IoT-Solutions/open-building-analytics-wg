/** External inspector only; no Runtime-installed late handler/marker wrapper. */
import type {
  Browser,
  BrowserContext,
  CDPSession,
  Page,
} from "@playwright/test";
import { writeFileSync, openSync, writeSync, closeSync } from "node:fs";
import { join } from "node:path";
import { randomUUID } from "node:crypto";
import { NestedSession } from "./nested";
import { awaitCleanupThenStop } from "./quiescence";
import { ScriptRealmHandshake } from "./script-realm";
import { startWorkerSampling } from "./worker-start";
import type { Capture as WorkerMetadata } from "./events";
interface Target {
  session: NestedSession;
  realm?: ScriptRealmHandshake;
  targetId: string;
  waiting: boolean;
  profilerToken: string;
  profilerStarted: boolean;
  detached: boolean;
  metadata?: WorkerMetadata & { profilerTokenAtPrelude?: string | null };
}
export class InspectorCapture {
  private targets = new Map<string, Target>();
  private setup: Promise<void>[] = [];
  private errors: string[] = [];
  private completed?: ReturnType<InspectorCapture["finishOnce"]>;
  private protocol: unknown[] = [];
  private constructor(
    private root: CDPSession,
    private pageSession: CDPSession,
    private folder: string,
    private mode: "script-realm" | "wall",
  ) {}
  static async start(
    browser: Browser,
    context: BrowserContext,
    page: Page,
    folder: string,
    mode: "script-realm" | "wall" = "script-realm",
  ) {
    const value = new InspectorCapture(
      await browser.newBrowserCDPSession(),
      await context.newCDPSession(page),
      folder,
      mode,
    );
    try {
      await value.begin();
      return value;
    } catch (error) {
      writeFileSync(
        join(folder, "capture-setup-error.json"),
        JSON.stringify({ error: String(error) }),
      );
      await value.root.send("Tracing.end").catch(() => {});
      await value.pageSession.detach().catch(() => {});
      await value.root.detach().catch(() => {});
      throw error;
    }
  }
  private async begin() {
    this.pageSession.on("Target.receivedMessageFromTarget", (e) =>
      this.targets.get(e.sessionId)?.session.receive(e.message),
    );
    this.pageSession.on("Target.detachedFromTarget", (e) => {
      const target = this.targets.get(e.sessionId);
      if (target) {
        target.detached = true;
        target.session.detached();
      }
    });
    this.pageSession.on("Target.attachedToTarget", (e) => {
      const session = new NestedSession(this.pageSession, e.sessionId);
      const token = randomUUID();
      const target: Target = {
        session,
        realm:
          this.mode === "script-realm"
            ? new ScriptRealmHandshake(session, e.targetInfo.url, token)
            : undefined,
        targetId: e.targetInfo.targetId,
        waiting: e.waitingForDebugger,
        profilerToken: token,
        profilerStarted: false,
        detached: false,
      };
      this.targets.set(e.sessionId, target);
      this.protocol.push({
        stage: "actual-target-attached",
        targetId: target.targetId,
        waiting: target.waiting,
      });
      this.setup.push(this.install(target));
    });
    await this.root.send("Tracing.start", {
      categories:
        "devtools.timeline,blink.user_timing,v8,disabled-by-default-devtools.timeline,disabled-by-default-v8.cpu_profiler",
      options: "record-as-much-as-possible",
      transferMode: "ReturnAsStream",
    });
    await this.pageSession.send("Profiler.enable");
    await this.pageSession.send("Profiler.setSamplingInterval", {
      interval: 1000,
    });
    await this.pageSession.send("Profiler.start");
    await this.pageSession.send("Target.setAutoAttach", {
      autoAttach: true,
      waitForDebuggerOnStart: true,
      flatten: false,
    });
  }
  private async install(target: Target) {
    try {
      await startWorkerSampling(target.session, target.realm, () => {
        target.profilerStarted = true;
        this.protocol.push({
          stage: "profiler-start-ack",
          targetId: target.targetId,
          mode: this.mode,
        });
      });
    } catch (error) {
      this.errors.push(target.targetId + ":" + String(error));
      await target.session
        .send("Runtime.runIfWaitingForDebugger")
        .catch((e) => this.errors.push(String(e)));
    }
  }
  finish() {
    return (this.completed ??= this.finishOnce());
  }
  private async finishOnce() {
    await Promise.allSettled(this.setup);
    for (const target of this.targets.values()) {
      try {
        if (target.detached)
          throw Error("Target terminated before complete capture");
        const realm = await target.realm?.finish();
        if (realm && !realm.acknowledged)
          this.errors.push(
            target.targetId + ":" + JSON.stringify(realm.errors),
          );
        target.metadata = await awaitCleanupThenStop(
          async () => {
            const response = await target.session.send<{
              result: { value?: Target["metadata"] };
              exceptionDetails?: unknown;
            }>("Runtime.evaluate", {
              expression: "globalThis.__obaSzvavDiagnostic",
              returnByValue: true,
            });
            if (response.exceptionDetails)
              throw Error(JSON.stringify(response.exceptionDetails));
            return response.result.value;
          },
          () => new Promise((resolve) => setTimeout(resolve, 10)),
          async (quiescenceReached) => {
            const { profile } = await target.session.send<{ profile: unknown }>(
              "Profiler.stop",
            );
            writeFileSync(
              join(this.folder, target.targetId + ".cpuprofile"),
              JSON.stringify(profile),
            );
            this.protocol.push({
              stage: "profiler-stop-ack",
              targetId: target.targetId,
              quiescenceReached,
              scope:
                "after bounded cleanup proof or explicit failed proof; metadata reads are observer noise",
            });
          },
        );
      } catch (error) {
        this.errors.push(target.targetId + ":" + String(error));
      }
    }
    try {
      const main = await this.pageSession.send("Profiler.stop");
      writeFileSync(
        join(this.folder, "main.cpuprofile"),
        JSON.stringify(main.profile),
      );
    } catch (error) {
      this.errors.push("Main profiler:" + String(error));
    }
    await this.finishTrace().catch((e) => this.errors.push(String(e)));
    const result = {
      mode: this.mode,
      cpuAttributionAllowed: false,
      errors: this.errors,
      protocol: this.protocol,
      samplingIntervalUs: 1000,
      targets: [...this.targets.values()].map(
        ({ session: _session, realm, ...target }) => {
          void _session;
          const bodyCovered =
            realm?.snapshot().acknowledged &&
            target.waiting &&
            target.profilerStarted &&
            target.metadata?.profilerTokenAtPrelude === target.profilerToken;
          return {
            ...target,
            ...(realm ? { scriptRealm: realm.snapshot() } : {}),
            coldCPU: {
              status:
                this.mode === "wall"
                  ? "UNQUALIFIED"
                  : bodyCovered
                    ? "original-worker-body-covered"
                    : "HOLD",
              scope:
                this.mode === "wall"
                  ? "Partial post-Profiler.start sampling interval only; original-body/process-cold and complete/exclusive CPU attribution unqualified"
                  : "Actual script-realm call-frame token acknowledged before resume and first prelude body; browser/bootstrap/import parsing CPU unclaimed",
            },
          };
        },
      ),
      overhead:
        "Inspector startup pause, markers, query-cache perturbation and post-clock retained worker lifetime; never subtracted for acceptance",
      wasmNames:
        "Raw functions/indices only unless separately proven current noncustom-section map",
    };
    writeFileSync(
      join(this.folder, "capture.json"),
      JSON.stringify(result, null, 2),
    );
    await this.pageSession
      .send("Target.setAutoAttach", {
        autoAttach: false,
        waitForDebuggerOnStart: false,
        flatten: false,
      })
      .catch(() => {});
    await this.pageSession.detach();
    await this.root.detach();
    return result;
  }
  private async finishTrace() {
    const complete = new Promise<{ stream?: string }>((resolve, reject) => {
      const timeout = setTimeout(
        () => reject(Error("Trace completion timeout")),
        30000,
      );
      this.root.once("Tracing.tracingComplete", (e) => {
        clearTimeout(timeout);
        if (e.dataLossOccurred) this.errors.push("Trace reports lost data");
        resolve(e);
      });
    });
    await this.root.send("Tracing.end");
    const { stream } = await complete;
    if (!stream) throw Error("No trace stream");
    const fd = openSync(join(this.folder, "trace.json"), "wx");
    let bytes = 0;
    try {
      for (;;) {
        const chunk = await this.root.send("IO.read", {
          handle: stream,
          size: 65536,
        });
        const body = Buffer.from(
          chunk.data,
          chunk.base64Encoded ? "base64" : "utf8",
        );
        bytes += body.length;
        if (bytes > 256 * 1024 ** 2) throw Error("Trace exceeds bounded256MiB");
        writeSync(fd, body);
        if (chunk.eof) break;
      }
    } finally {
      closeSync(fd);
      await this.root.send("IO.close", { handle: stream });
    }
  }
}
