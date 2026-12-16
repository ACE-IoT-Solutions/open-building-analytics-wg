import {
  computed,
  markRaw,
  onMounted,
  onUnmounted,
  ref,
  shallowRef,
} from "vue";
import type { Rule } from "../content";
import { ResetTrimEngine } from "./runtime";
import type { Snapshot } from "./protocol";
import {
  sourceSyntax,
  editOverride,
  effectiveRequest,
  type Overrides,
} from "./overrides";
export function useResetTrim(rule: Rule) {
  const request = ref(""),
    selected = ref(rule.workedExample),
    ready = ref(false),
    busy = ref(false),
    error = ref(""),
    nativeJson = ref("");
  const engine = shallowRef<ResetTrimEngine>(),
    snapshot = shallowRef<Snapshot>(),
    overrides = shallowRef<Overrides>({ values: {} });
  const overrideEntries = computed(() =>
    Object.entries(overrides.value.values),
  );
  // Cache input syntax spans only; no assessed values or native results are cached.
  const syntax = computed(() => {
    try {
      return sourceSyntax(request.value);
    } catch {
      return undefined;
    }
  });
  let revision = 0,
    active = false,
    pending = false;
  function effective() {
    return effectiveRequest(
      request.value,
      overrides.value,
      syntax.value?.spans,
    );
  }
  function invalidate(retainInput = false) {
    revision++;
    pending = false;
    snapshot.value = undefined;
    nativeJson.value = "";
    error.value = "";
    void (
      retainInput ? engine.value?.invalidate() : engine.value?.clear()
    )?.catch(() => {});
  }
  async function evaluate() {
    if (active) {
      pending = true;
      return;
    }
    if (!engine.value) return;
    active = true;
    busy.value = true;
    const current = revision;
    try {
      const value = await engine.value.evaluate(rule.id, effective(), 0);
      if (current === revision) snapshot.value = value;
    } catch (value) {
      if (current === revision) {
        const failure = value as { nativeJson?: string };
        error.value = String(value);
        nativeJson.value = failure.nativeJson || "";
      }
    } finally {
      active = false;
      busy.value = false;
      if (pending) {
        pending = false;
        void evaluate();
      }
    }
  }
  function submit() {
    invalidate();
    void evaluate();
  }
  function changed() {
    overrides.value = { values: {} };
    invalidate();
  }
  function load() {
    const vector = rule.resetTrimVectors?.find(
      (v) => v.case.case_id === selected.value,
    );
    if (!vector) return;
    overrides.value = { values: {} };
    request.value = vector.requestJson;
    submit();
  }
  function value(name: string) {
    try {
      const params = JSON.parse(
        overrides.value.parameters ?? syntax.value?.parameters ?? "",
      );
      const v = Object.hasOwn(params, name)
        ? params[name]
        : rule.parameters.find((p) => p.name === name)?.default;
      return typeof v === "number" && Number.isFinite(v) ? v : "";
    } catch {
      return "";
    }
  }
  function poll() {
    try {
      const v = JSON.parse(overrides.value.poll ?? syntax.value?.poll ?? "");
      return typeof v === "number" && Number.isFinite(v) ? v : "";
    } catch {
      return "";
    }
  }
  function edit(name: string, text: string) {
    try {
      const next = editOverride(syntax.value, overrides.value, name, text);
      // Validate fragment locations before committing an atomic control edit.
      effectiveRequest(request.value, next, syntax.value?.spans);
      overrides.value = next;
      invalidate(true);
      // Preserve the result region geometry during this coalesced evaluation.
      // Its cleared contents stay hidden and inert until a fresh snapshot arrives.
      busy.value = true;
      const current = revision;
      queueMicrotask(() => {
        if (current === revision) void evaluate();
        else if (!active) busy.value = false;
      });
    } catch (value) {
      invalidate();
      error.value = String(value);
    }
  }
  async function upload(event: Event) {
    const input = event.target as HTMLInputElement,
      file = input.files?.[0];
    changed();
    const current = revision;
    try {
      if (file) {
        const text = await file.text();
        if (current === revision) request.value = text;
      }
    } catch (value) {
      if (current === revision) error.value = String(value);
    }
    input.value = "";
  }
  async function download() {
    const current = snapshot.value,
      version = revision;
    let text = nativeJson.value;
    if (current && engine.value)
      text = (await engine.value.export(current.token)).resultJson;
    if (version !== revision || !text) return;
    save(text, "native");
  }
  function save(text: string, kind: string) {
    const url = URL.createObjectURL(
      new Blob([text], { type: "application/json" }),
    );
    const a = document.createElement("a");
    a.href = url;
    a.download = `${rule.id}-${kind}.json`;
    a.click();
    URL.revokeObjectURL(url);
  }
  function downloadEffective() {
    try {
      save(effective(), "effective-request");
    } catch (value) {
      invalidate();
      error.value = String(value);
    }
  }
  function applyEffective() {
    try {
      const text = effective();
      changed();
      request.value = text;
    } catch (value) {
      invalidate();
      error.value = String(value);
    }
  }
  function clearOverrides() {
    overrides.value = { values: {} };
    invalidate(true);
    void evaluate();
  }
  async function start() {
    const worker = markRaw(new ResetTrimEngine());
    engine.value = worker;
    try {
      await worker.boot(rule.id);
      if (engine.value === worker) ready.value = true;
    } catch (value) {
      if (engine.value === worker) error.value = String(value);
    }
  }
  function clear() {
    overrides.value = { values: {} };
    invalidate();
    request.value = "";
    engine.value?.close();
    ready.value = false;
    void start();
  }
  onMounted(start);
  onUnmounted(() => {
    revision++;
    engine.value?.close();
    engine.value = undefined;
    request.value = "";
    nativeJson.value = "";
    snapshot.value = undefined;
    overrides.value = { values: {} };
  });
  return {
    request,
    selected,
    ready,
    busy,
    error,
    nativeJson,
    engine,
    snapshot,
    overrideEntries,
    load,
    changed,
    submit,
    value,
    poll,
    edit,
    upload,
    download,
    downloadEffective,
    applyEffective,
    clearOverrides,
    clear,
  };
}
