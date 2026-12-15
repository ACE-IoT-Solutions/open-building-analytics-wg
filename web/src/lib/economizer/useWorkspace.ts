import {
  computed,
  markRaw,
  onMounted,
  onUnmounted,
  ref,
  shallowRef,
} from "vue";
import type { Rule } from "../content";
import { exactJson } from "../aircx/transport";
import { EconomizerEngine } from "./runtime";
import type { Snapshot } from "./protocol";
import { exampleFiles } from "./examples";
import { editParameter } from "./parameters";
export function useEconomizerWorkspace(rule: Rule) {
  const weatherAllowed = ["openfdd.econ-3", "openfdd.econ-6"].includes(rule.id);
  const vectors = rule.economizerVectors || [];
  const selected = ref(rule.workedExample);
  const form = ref<HTMLFormElement>();
  const index = ref(0),
    inputVersion = ref(0);
  const binding = ref(""),
    params = ref("{}"),
    clock = ref(""),
    identity = ref(""),
    weatherClock = ref("");
  const file = shallowRef<File>(),
    weatherFile = shallowRef<File>();
  const snapshot = shallowRef<Snapshot>(),
    engine = shallowRef<EconomizerEngine>();
  const ready = ref(false),
    busy = ref(false),
    error = ref("");
  const sourceKind = ref("No input loaded");
  const loadedNames = computed(() =>
    [file.value?.name, weatherFile.value?.name].filter(Boolean).join("; "),
  );
  let revision = 0,
    evaluationActive = false,
    pendingParameters: boolean | undefined,
    qualifiedSource = false;
  function invalidate(preserveSource = false, markEdited = true) {
    if (markEdited && sourceKind.value.startsWith("Bundled literal example:"))
      sourceKind.value = sourceKind.value.replace(
        "Bundled literal example:",
        "Edited literal example:",
      );
    revision++;
    snapshot.value = undefined;
    error.value = "";
    busy.value = false;
    pendingParameters = undefined;
    if (!preserveSource) {
      qualifiedSource = false;
      inputVersion.value++;
      index.value = 0;
    }
    void (
      preserveSource ? engine.value?.invalidate() : engine.value?.clear()
    )?.catch(() => {});
  }
  function choose(event: Event, weather = false) {
    invalidate();
    sourceKind.value = "Caller-owned CSV";
    const selectedFile = (event.target as HTMLInputElement).files?.[0];
    if (weather) weatherFile.value = selectedFile;
    else file.value = selectedFile;
  }
  async function evaluate(parametersOnly = false) {
    if (evaluationActive) {
      pendingParameters = parametersOnly;
      return;
    }
    evaluationActive = true;
    const current = revision;
    busy.value = true;
    error.value = "";
    try {
      if (!engine.value) throw new Error("Native worker is unavailable.");
      let result: Snapshot;
      if (parametersOnly)
        result = await engine.value.parameters(
          rule.id,
          params.value,
          index.value,
        );
      else {
        if (!file.value) throw new Error("Select a qualified history CSV.");
        const command = {
          type: "csv" as const,
          viewIndex: index.value,
          ruleId: rule.id,
          clock: clock.value,
          identity: identity.value,
          bindingJson: binding.value,
          paramsJson: params.value,
          weatherClock: weatherClock.value,
          bytes: await file.value.arrayBuffer(),
          weatherBytes: weatherFile.value
            ? await weatherFile.value.arrayBuffer()
            : undefined,
        };
        if (current !== revision) return;
        result = await engine.value.csv(command);
      }
      if (current === revision) {
        snapshot.value = result;
        qualifiedSource = true;
      }
    } catch (failure) {
      if (current === revision) error.value = String(failure);
    } finally {
      if (current === revision) busy.value = false;
      evaluationActive = false;
      if (pendingParameters !== undefined) {
        const pending = pendingParameters;
        pendingParameters = undefined;
        void evaluate(pending);
      }
    }
  }
  function submit() {
    invalidate(false, false);
    void evaluate();
  }
  function parametersEdited() {
    const rerun = qualifiedSource;
    const canEvaluate = !!file.value && ready.value;
    invalidate(rerun);
    const current = revision;
    if (canEvaluate)
      queueMicrotask(() => {
        if (current === revision) void evaluate(rerun);
      });
  }
  function parameterControl(name: string, text: string) {
    try {
      params.value = editParameter(params.value, name, text);
      parametersEdited();
    } catch (failure) {
      invalidate(qualifiedSource);
      error.value = String(failure);
    }
  }
  async function loadExample() {
    invalidate(false, false);
    try {
      const vector = vectors.find((item) => item.case.id === selected.value);
      if (!vector) throw new Error("Select a literal worked example.");
      const files = exampleFiles(vector);
      form.value
        ?.querySelectorAll<HTMLInputElement>('input[type="file"]')
        .forEach((input) => {
          input.value = "";
        });
      file.value = files.history;
      weatherFile.value = files.weather;
      clock.value = "timestamp_utc";
      identity.value = "equipment_id";
      weatherClock.value = "timestamp_utc";
      binding.value = exactJson(vector.case.economizerBinding, 2);
      params.value = exactJson(vector.case.params, 2);
      sourceKind.value = `Bundled literal example: ${vector.case.id}`;
      await evaluate();
    } catch (failure) {
      error.value = String(failure);
    }
  }
  async function download() {
    const active = snapshot.value;
    if (!active || !engine.value) return;
    try {
      const value = await engine.value.export(active.token);
      if (snapshot.value !== active) return;
      const url = URL.createObjectURL(
        new Blob([value.resultJson], { type: "application/json" }),
      );
      const link = document.createElement("a");
      link.href = url;
      link.download = `${rule.id}-native-result.json`;
      link.click();
      URL.revokeObjectURL(url);
    } catch (failure) {
      error.value = String(failure);
    }
  }
  async function start() {
    const active = markRaw(new EconomizerEngine());
    engine.value = active;
    try {
      await active.boot(rule.id);
      if (engine.value === active) ready.value = true;
    } catch (failure) {
      if (engine.value === active) error.value = String(failure);
    }
  }
  function clear() {
    invalidate();
    engine.value?.close();
    ready.value = false;
    file.value = undefined;
    weatherFile.value = undefined;
    binding.value = "";
    params.value = "{}";
    clock.value = "";
    identity.value = "";
    weatherClock.value = "";
    sourceKind.value = "No input loaded";
    form.value?.reset();
    void start();
  }
  onMounted(start);
  onUnmounted(() => {
    invalidate();
    engine.value?.close();
    engine.value = undefined;
    file.value = undefined;
    weatherFile.value = undefined;
  });
  return {
    form,
    index,
    inputVersion,
    weatherAllowed,
    vectors,
    selected,
    binding,
    params,
    clock,
    identity,
    weatherClock,
    snapshot,
    engine,
    ready,
    busy,
    error,
    sourceKind,
    loadedNames,
    invalidate: () => invalidate(),
    choose,
    submit,
    parametersEdited,
    parameterControl,
    loadExample,
    download,
    clear,
  };
}
