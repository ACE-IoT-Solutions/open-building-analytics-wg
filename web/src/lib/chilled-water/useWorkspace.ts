/** UI ownership only. No request parsing, binding inference or scientific arithmetic. */
import { computed, ref, shallowRef } from "vue";
import type { Rule } from "../content";
import { ChilledWaterEngine, ChilledWaterError } from "./runtime";
import { bindChilledWaterOwnership } from "./ownership";
import { envelope } from "./response";
import type { NativeError, Snapshot, Window } from "./protocol";
import {
  available,
  examples,
  pinnedBytes,
  download,
  MANIFEST,
  QUALIFIED,
  type Asset,
  type Example,
} from "./presentation";
export type Engine = Pick<
  ChilledWaterEngine,
  "boot" | "evaluate" | "window" | "export" | "clear" | "close"
>;
interface Dependencies {
  engine?: (invalidated: (error: Error) => void) => Engine;
  bytes?: (asset: Asset) => Promise<Uint8Array>;
  save?: typeof download;
}
export function useChilledWaterWorkspace(
  rule: () => Rule,
  dependencies: Dependencies = {},
) {
  const declared = computed(() => available(rule()));
  const inventory = shallowRef<Example[]>([]),
    selected = ref("");
  const text = ref(""),
    invalidBytes = ref(false),
    originalBytes = ref(false);
  const busy = ref(false),
    error = ref(""),
    nativeJson = ref("");
  const snapshot = shallowRef<Snapshot>(),
    view = shallowRef<Window>();
  const refusal = shallowRef<NativeError>();
  let bytes: Uint8Array | undefined,
    engine: Engine | undefined,
    revision = 0;
  const load = dependencies.bytes ?? pinnedBytes,
    save = dependencies.save ?? download;
  function invalidate() {
    revision++;
    snapshot.value = undefined;
    view.value = undefined;
    refusal.value = undefined;
    nativeJson.value = "";
    error.value = "";
    busy.value = false;
    void engine?.clear().catch(() => {});
  }
  function failed(failure: unknown, epoch: number) {
    if (epoch !== revision) return;
    error.value = String(failure);
    if (failure instanceof ChilledWaterError && failure.nativeJson) {
      nativeJson.value = failure.nativeJson;
      try {
        const native = envelope(failure.nativeJson);
        if ("error" in native) refusal.value = native.error;
      } catch {
        /* Keep original wire visible if a transport envelope is malformed. */
      }
    }
  }
  function owner(): Engine {
    if (!engine) {
      const current: Engine = (
        dependencies.engine ??
        ((callback: (error: Error) => void) => new ChilledWaterEngine(callback))
      )((failure) => {
        if (engine !== current) return;
        engine = undefined;
        revision++;
        snapshot.value = undefined;
        view.value = undefined;
        refusal.value = undefined;
        nativeJson.value = "";
        busy.value = false;
        failed(failure, revision);
      });
      engine = current;
    }
    return engine;
  }
  async function boot(current: Engine) {
    const reply = await current.boot(rule().id);
    if (
      !reply ||
      typeof reply !== "object" ||
      Array.isArray(reply) ||
      Object.keys(reply).join() !== "ready" ||
      !("ready" in reply) ||
      reply.ready !== true
    ) {
      current.close();
      if (engine === current) engine = undefined;
      throw new Error("CHW native boot did not acknowledge availability.");
    }
  }
  function display(raw: Uint8Array) {
    bytes = raw.slice();
    originalBytes.value = true;
    try {
      text.value = new TextDecoder("utf-8", {
        fatal: true,
        ignoreBOM: true,
      }).decode(raw);
      invalidBytes.value = false;
    } catch {
      text.value = "";
      invalidBytes.value = true;
    }
  }
  function edit(value: string) {
    invalidate();
    bytes = undefined;
    originalBytes.value = false;
    invalidBytes.value = false;
    selected.value = "";
    text.value = value;
  }
  async function loadExamples() {
    if (!declared.value) return;
    invalidate();
    const epoch = revision;
    busy.value = true;
    try {
      await boot(owner());
      if (epoch !== revision) return;
      const raw = await load({ url: "./" + MANIFEST, sha256: QUALIFIED });
      if (epoch !== revision) return;
      // Metadata only: request assets remain untouched bytes.
      const data: unknown = JSON.parse(
        new TextDecoder("utf-8", { fatal: true }).decode(raw),
      );
      inventory.value = examples(rule(), data);
    } catch (failure) {
      failed(failure, epoch);
    } finally {
      if (epoch === revision) busy.value = false;
    }
  }
  async function choose() {
    invalidate();
    bytes = undefined;
    originalBytes.value = false;
    text.value = "";
    invalidBytes.value = false;
    const row = inventory.value.find((item) => item.id === selected.value),
      epoch = revision;
    if (!row || !declared.value) return;
    busy.value = true;
    try {
      await boot(owner());
      if (epoch !== revision) return;
      const raw = await load(row.request);
      if (epoch === revision) display(raw);
    } catch (failure) {
      failed(failure, epoch);
    } finally {
      if (epoch === revision) busy.value = false;
    }
  }
  async function upload(file?: Pick<File, "arrayBuffer">) {
    invalidate();
    selected.value = "";
    bytes = undefined;
    text.value = "";
    originalBytes.value = false;
    invalidBytes.value = false;
    if (!declared.value || !file) return;
    const epoch = revision;
    busy.value = true;
    try {
      await boot(owner());
      if (epoch !== revision) return;
      const raw = await file.arrayBuffer();
      if (epoch === revision) display(new Uint8Array(raw));
    } catch (failure) {
      failed(failure, epoch);
    } finally {
      if (epoch === revision) busy.value = false;
    }
  }
  function checkedWindow(result: Window, active: Snapshot, start: number) {
    if (
      result.token !== active.token ||
      result.start !== start ||
      result.total !== active.total ||
      result.mode !== active.mode ||
      result.groups.length > 200
    )
      throw new Error(
        "Fresh CHW result page does not match its native snapshot.",
      );
    return result;
  }
  async function evaluate() {
    if (!declared.value) return;
    invalidate();
    const epoch = revision;
    busy.value = true;
    try {
      const current = owner();
      await boot(current);
      if (epoch !== revision) return;
      const result = await current.evaluate(rule().id, bytes ?? text.value);
      if (epoch !== revision) return;
      const first = checkedWindow(
        await current.window(result.token, 0),
        result,
        0,
      );
      if (epoch !== revision) return;
      snapshot.value = result;
      view.value = first;
      refusal.value = result.error;
    } catch (failure) {
      if (epoch === revision) {
        invalidate();
        failed(failure, revision);
      }
    } finally {
      if (epoch === revision) busy.value = false;
    }
  }
  async function page(start: number) {
    const active = snapshot.value,
      current = engine,
      epoch = revision;
    if (!active || !current || busy.value) return;
    busy.value = true;
    try {
      const next = checkedWindow(
        await current.window(active.token, start),
        active,
        start,
      );
      if (epoch === revision && snapshot.value?.token === active.token)
        view.value = next;
    } catch (failure) {
      if (epoch === revision) {
        invalidate();
        failed(failure, revision);
      }
    } finally {
      if (epoch === revision) busy.value = false;
    }
  }
  async function exportResult(kind: "request" | "response") {
    const active = snapshot.value,
      current = engine,
      epoch = revision;
    if (!active || !current || busy.value) return;
    busy.value = true;
    try {
      const result = await current.export(active.token);
      if (epoch === revision && snapshot.value?.token === active.token)
        save(
          `chw1-${kind}.json`,
          kind === "request" ? result.request : result.resultJson,
        );
    } catch (failure) {
      if (epoch === revision) {
        invalidate();
        failed(failure, revision);
      }
    } finally {
      if (epoch === revision) busy.value = false;
    }
  }
  function clear() {
    invalidate();
    engine?.close();
    engine = undefined;
    bytes = undefined;
    text.value = "";
    invalidBytes.value = false;
    originalBytes.value = false;
    selected.value = "";
  }
  bindChilledWaterOwnership(
    rule,
    () => declared.value,
    () => {
      clear();
      inventory.value = [];
    },
  );
  return {
    declared,
    inventory,
    selected,
    text,
    invalidBytes,
    originalBytes,
    busy,
    error,
    nativeJson,
    snapshot,
    view,
    refusal,
    edit,
    loadExamples,
    choose,
    upload,
    evaluate,
    page,
    exportResult,
    clear,
    downloadRefusal: () => save("chw1-native-refusal.json", nativeJson.value),
  };
}
