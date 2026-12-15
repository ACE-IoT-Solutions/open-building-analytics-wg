import { markRaw, onMounted, onUnmounted, ref, shallowRef } from "vue";
import type { Rule } from "../content";
import { exactJson } from "../aircx/transport";
import { editParameter } from "../economizer/parameters";
import { presetCsv } from "./transport";
import { VpaccEngine } from "./runtime";
import type { Snapshot } from "./protocol";
export function useVpaccWorkspace(rule: Rule) {
  const selected = ref(rule.workedExample),
    binding = ref(""),
    params = ref("{}"),
    frame = ref(""),
    mode = ref("json"),
    scope = ref("No history loaded");
  const engine = shallowRef<VpaccEngine>(),
    snapshot = shallowRef<Snapshot>(),
    file = shallowRef<File>();
  const ready = ref(false),
    busy = ref(false),
    error = ref(""),
    index = ref(0),
    inputVersion = ref(0),
    form = ref<HTMLFormElement>();
  let revision = 0,
    qualified = false,
    active = false,
    pending: boolean | undefined;
  function invalidate(preserve = false) {
    revision++;
    snapshot.value = undefined;
    error.value = "";
    busy.value = false;
    pending = undefined;
    if (!preserve) {
      qualified = false;
      index.value = 0;
      inputVersion.value++;
    }
    if (scope.value.startsWith("Educational hand preset:"))
      scope.value = scope.value.replace(
        "Educational hand preset:",
        "Edited hand preset:",
      );
    void (preserve ? engine.value?.invalidate() : engine.value?.clear())?.catch(
      () => {},
    );
  }
  async function evaluate(parametersOnly = false) {
    if (active) {
      pending = parametersOnly;
      return;
    }
    active = true;
    busy.value = true;
    const current = revision;
    try {
      if (!engine.value) throw new Error("Native assets unavailable.");
      let result: Snapshot;
      if (parametersOnly)
        result = await engine.value.parameters(
          rule.id,
          params.value,
          index.value,
        );
      else if (mode.value === "csv") {
        if (!file.value)
          throw new Error(
            "Choose a canonical SI CSV with timestamp_utc and equipment_id.",
          );
        const bindingText = binding.value,
          paramText = params.value,
          bytes = await file.value.arrayBuffer();
        if (current !== revision) return;
        result = await engine.value.csv(
          rule.id,
          bytes,
          bindingText,
          paramText,
          index.value,
        );
      } else
        result = await engine.value.fragments(
          rule.id,
          frame.value,
          binding.value,
          params.value,
          index.value,
        );
      if (current === revision) {
        snapshot.value = result;
        qualified = true;
      }
    } catch (value) {
      if (current === revision) error.value = String(value);
    } finally {
      active = false;
      if (current === revision) busy.value = false;
      if (pending !== undefined) {
        const next = pending;
        pending = undefined;
        void evaluate(next);
      }
    }
  }
  function submit() {
    invalidate();
    void evaluate();
  }
  function parametersEdited() {
    const reuse = qualified;
    invalidate(reuse);
    const current = revision;
    if (reuse)
      queueMicrotask(() => {
        if (current === revision) void evaluate(true);
      });
  }
  function coverage(text: string) {
    try {
      params.value = editParameter(params.value, "coverageFloor", text);
      parametersEdited();
    } catch (value) {
      invalidate(qualified);
      error.value = String(value);
    }
  }
  async function load() {
    invalidate();
    try {
      const vector = rule.vectors.find(
        (item) => item.case.id === selected.value,
      );
      if (!vector || !("vpaccBinding" in vector.case))
        throw new Error("A complete VPACC hand fixture is required.");
      binding.value = exactJson(vector.case.vpaccBinding, 2);
      params.value = exactJson(vector.case.params, 2);
      if (vector.typedInputFrame !== undefined) {
        frame.value = exactJson(vector.typedInputFrame);
        mode.value = "json";
        file.value = undefined;
      } else {
        if ("typedInput" in vector.case)
          throw new Error(
            "Authoritative typed fixture required; CSV projection cannot supply its cell types.",
          );
        frame.value = "";
        file.value = new File(
          [
            presetCsv(
              vector.input,
              rule.roles.required.map((role) => role.name),
            ),
          ],
          `${vector.case.id}-input.csv`,
          { type: "text/csv" },
        );
        mode.value = "csv";
      }
      form.value
        ?.querySelectorAll<HTMLInputElement>("input[type=file]")
        .forEach((input) => {
          input.value = "";
        });
      scope.value = `Educational hand preset: ${vector.case.id}; toy calibration, not a universal commissioned baseline`;
      await evaluate();
    } catch (value) {
      error.value = String(value);
    }
  }
  function choose(event: Event) {
    invalidate();
    file.value = (event.target as HTMLInputElement).files?.[0];
    scope.value = `Caller-owned CSV: ${file.value?.name || "none"}`;
  }
  async function download() {
    const current = snapshot.value;
    if (!current || !engine.value) return;
    try {
      const value = await engine.value.export(current.token);
      if (current !== snapshot.value) return;
      const url = URL.createObjectURL(
        new Blob([value.resultJson], { type: "application/json" }),
      );
      const link = document.createElement("a");
      link.href = url;
      link.download = `${rule.id}-rich-native.json`;
      link.click();
      URL.revokeObjectURL(url);
    } catch (value) {
      error.value = String(value);
    }
  }
  async function start() {
    const worker = markRaw(new VpaccEngine());
    engine.value = worker;
    try {
      await worker.boot(rule.id);
      if (engine.value === worker) ready.value = true;
    } catch (value) {
      if (engine.value === worker) error.value = String(value);
    }
  }
  function clear() {
    invalidate();
    engine.value?.close();
    ready.value = false;
    binding.value = "";
    params.value = "{}";
    frame.value = "";
    mode.value = "json";
    file.value = undefined;
    scope.value = "No history loaded";
    form.value?.reset();
    void start();
  }
  onMounted(start);
  onUnmounted(() => {
    invalidate();
    engine.value?.close();
    engine.value = undefined;
    file.value = undefined;
  });
  return {
    selected,
    binding,
    params,
    frame,
    mode,
    scope,
    engine,
    snapshot,
    ready,
    busy,
    error,
    index,
    inputVersion,
    form,
    invalidate: () => invalidate(),
    submit,
    parametersEdited,
    coverage,
    load,
    choose,
    download,
    clear,
  };
}
