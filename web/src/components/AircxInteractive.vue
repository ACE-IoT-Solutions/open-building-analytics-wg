<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, shallowRef, toRaw } from "vue";
import type { Rule } from "../lib/content";
import { AircxEngine } from "../lib/aircx/runtime";
import type { AircxSnapshot } from "../lib/aircx/protocol";
import { exactJson, exampleFrame, requestJson } from "../lib/aircx/transport";
import AircxNativeResults from "./AircxNativeResults.vue";
const props = defineProps<{ rule: Rule }>();
const temporary = import.meta.env.VITE_AIRCX_VALIDATION_OVERLAY === "true";
const vectors = computed(() => toRaw(props.rule).aircxVectors || []);
const selected = ref(props.rule.workedExample);
const mode = ref<"example" | "csv">("example");
const bindingText = ref(""),
  parametersText = ref("{}"),
  frameText = ref("");
const clockColumn = ref(""),
  clockKind = ref<"" | "utc" | "micros">("");
const file = shallowRef<File>();
const fileInput = ref<HTMLInputElement>();
const snapshot = shallowRef<AircxSnapshot>();
const engine = shallowRef<AircxEngine>();
const ready = ref(false);
const error = ref(""),
  busy = ref(false),
  edited = ref(false);
let revision = 0;
let provenance: Record<string, unknown> = {};
function invalidate(markEdited = true) {
  revision++;
  snapshot.value = undefined;
  error.value = "";
  if (markEdited) edited.value = true;
  void engine.value?.clear().catch(() => {
    /* Closing the worker discards this transport acknowledgement. */
  });
}
function loadExample() {
  invalidate(false);
  edited.value = false;
  const vector =
    vectors.value.find((item) => item.case.id === selected.value) ||
    vectors.value[0];
  if (!vector) return;
  selected.value = vector.case.id;
  bindingText.value = exactJson(vector.case.binding, 2);
  parametersText.value = exactJson(vector.case.parameters, 2);
  frameText.value = exactJson(exampleFrame(vector.case.input));
}
function changeMode() {
  invalidate(false);
  file.value = undefined;
  clockColumn.value = "";
  clockKind.value = "";
  if (mode.value === "example") loadExample();
  else {
    bindingText.value = "";
    parametersText.value = "{}";
    frameText.value = "";
    edited.value = true;
  }
}
function chooseFile(event: Event) {
  invalidate();
  file.value = (event.target as HTMLInputElement).files?.[0];
}
async function evaluate() {
  invalidate(false);
  const current = revision;
  busy.value = true;
  try {
    if (!engine.value) throw new Error("Native worker not ready.");
    let result: AircxSnapshot;
    if (mode.value === "csv") {
      if (!file.value || !clockColumn.value || !clockKind.value)
        throw new Error(
          "Choose a CSV and explicitly declare its clock column and representation.",
        );
      if (file.value.size > 64 * 1024 * 1024)
        throw new Error("CSV exceeds the 64 MiB local viewer limit.");
      provenance = {
        kind: "user-supplied-csv",
        filename: file.value.name,
        bytes: file.value.size,
        clockColumn: clockColumn.value,
        clockKind: clockKind.value,
        commissionedBindingNotVerified: true,
      };
      const activeFile = file.value,
        binding = bindingText.value,
        parameters = parametersText.value,
        column = clockColumn.value,
        kind = clockKind.value;
      const bytes = await activeFile.arrayBuffer();
      if (revision !== current) return;
      const digest = await crypto.subtle.digest("SHA-256", bytes);
      if (revision !== current) return;
      provenance.csvSha256 = [...new Uint8Array(digest)]
        .map((value) => value.toString(16).padStart(2, "0"))
        .join("");
      result = await engine.value.evaluateCsv(
        props.rule.id,
        bytes,
        column,
        kind,
        binding,
        parameters,
      );
    } else {
      const source = vectors.value.find(
        (item) => item.case.id === selected.value,
      );
      provenance = {
        operativeInputCorrection: source?.inputCorrection ?? null,
        reviewedMetadataFreeze:
          "9bbce25d0bacb32f4d1b6314ade2498ac5ba731a9c003d9c57023af48b8cc345",
        kind: edited.value ? "edited-hand-example" : "reviewed-hand-example",
        caseId: selected.value,
        frozenCorpus:
          "c28f5045144207f6e5e7e6473f4fba542f1cb67f1f91de06c8d1fe851a4eca48",
        syntheticBinding: true,
      };
      result = await engine.value.evaluate(
        props.rule.id,
        requestJson(frameText.value, bindingText.value, parametersText.value),
      );
    }
    if (revision === current) snapshot.value = result;
  } catch (failure) {
    if (revision === current) error.value = String(failure);
  } finally {
    busy.value = false;
  }
}
async function exportSnapshot() {
  const current = revision,
    active = snapshot.value;
  if (!active || !engine.value) return;
  try {
    const value = await engine.value.export(active.token);
    if (revision !== current) return;
    const content = `{"schemaVersion":"aircx-workspace-v1","provenance":${JSON.stringify(provenance)},"requestJson":${JSON.stringify(value.requestJson)},"result":${value.resultJson}}`;
    const url = URL.createObjectURL(
      new Blob([content], { type: "application/json" }),
    );
    const link = document.createElement("a");
    link.href = url;
    link.download = `${props.rule.id}-native-snapshot.json`;
    link.click();
    URL.revokeObjectURL(url);
  } catch (failure) {
    error.value = String(failure);
  }
}
async function startEngine() {
  const active = new AircxEngine();
  engine.value = active;
  try {
    await active.boot(props.rule.id);
    if (engine.value === active) ready.value = true;
  } catch (failure) {
    if (engine.value === active) error.value = String(failure);
  }
}
function clearSession() {
  invalidate(false);
  engine.value?.close();
  ready.value = false;
  busy.value = false;
  file.value = undefined;
  if (fileInput.value) fileInput.value.value = "";
  mode.value = "csv";
  bindingText.value = "";
  parametersText.value = "{}";
  frameText.value = "";
  clockColumn.value = "";
  clockKind.value = "";
  edited.value = false;
  void startEngine();
}
onMounted(() => {
  loadExample();
  void startEngine();
});
onUnmounted(() => {
  revision++;
  engine.value?.close();
  engine.value = undefined;
  file.value = undefined;
});
</script>
<template>
  <section class="aircx-interactive" aria-label="Native C6 workspace">
    <h3>Evaluate a completed-window condition</h3>
    <p v-if="temporary" role="note">
      Temporary Rust-only capability overlay for validation. Production C6 cards
      remain unavailable until coordinated native admission.
    </p>
    <p>
      Educational screening, not commissioned controls. The native worker owns
      the complete ten-field result. Browser code transports clocks and displays
      native records; it does not calculate a verdict or fault duration.
    </p>
    <aside aria-label="C6 data privacy">
      Input data, bindings and results stay in this browser session. Compute
      assets load before the CSV input is enabled. Nothing is uploaded,
      persisted or sent to an analytics receiver; only explicit downloads save a
      snapshot.
    </aside>
    <p role="status">
      {{
        ready
          ? "Native compute assets ready; inputs stay in browser memory."
          : "Loading native compute before CSV ingress…"
      }}
    </p>
    <label
      >Input source
      <select v-model="mode" @change="changeMode">
        <option value="example">Reviewed literal example</option>
        <option value="csv">Qualified user CSV</option>
      </select>
    </label>
    <label v-if="mode === 'example'"
      >Native hand example
      <select v-model="selected" @change="loadExample">
        <option
          v-for="item in vectors"
          :key="item.case.id"
          :value="item.case.id"
        >
          {{ item.case.title }}
        </option>
      </select>
    </label>
    <template v-else>
      <p>
        Provide your explicit JSON binding: exact equipment identity, ordered
        commissioned cohort members, canonical SI units, operation proof,
        calendar and schedule. No point, unit, proof, ontology or physical
        relationship is inferred.
      </p>
      <label
        >Local CSV<input
          ref="fileInput"
          type="file"
          :disabled="!ready || busy"
          accept=".csv,text/csv"
          @change="chooseFile"
      /></label>
      <label
        >CSV clock column<input v-model="clockColumn" @input="invalidate()"
      /></label>
      <label
        >CSV clock representation<select
          v-model="clockKind"
          @change="invalidate()"
        >
          <option value="" disabled>Choose explicitly</option>
          <option value="utc">ASCII UTC text</option>
          <option value="micros">Exact integer epoch microseconds</option>
        </select></label
      >
      <p>
        Clock and identity text stay exact, including numeric-looking equipment
        labels. Numeric measurement cells use finite ASCII binary64 parsing;
        blanks are null and invalid text stays unknown. No Date.parse, epoch
        Float64 clock or interpolation is used. Local resource limits are 64
        MiB, 256 columns and 250,000 rows, not scientific profile limits.
      </p>
    </template>
    <label
      >Explicit C6 binding JSON<textarea
        v-model="bindingText"
        rows="9"
        spellcheck="false"
        @input="invalidate()"
      />
    </label>
    <label
      >Canonical SI parameter overrides JSON<textarea
        v-model="parametersText"
        rows="4"
        spellcheck="false"
        @input="invalidate()"
      />
    </label>
    <p>
      Overrides remain finite numeric binary64 values. Native parameter evidence
      exposes actual defaults, explicit overrides, source units and wireHex.
      Source evidence is not an override channel.
    </p>
    <details v-if="mode === 'example'">
      <summary>Exact original observation table</summary>
      <pre tabindex="0" role="region" aria-label="Original C6 observations">{{
        frameText
      }}</pre>
    </details>
    <p v-if="edited && mode === 'example'">
      Inputs were edited. Any prior result and export are invalidated; this is
      no longer the unchanged reviewed hand example.
    </p>
    <button :disabled="busy || !ready" @click="evaluate">
      {{ busy ? "Native evaluation running…" : "Evaluate native C6" }}
    </button>
    <button :disabled="!snapshot || busy" @click="exportSnapshot">
      Export native C6 snapshot
    </button>
    <button @click="clearSession">Clear C6 session</button>
    <p v-if="error" role="alert">{{ error }}</p>
    <p v-if="!snapshot && !error" role="status">
      No current native result. Bind and evaluate explicitly.
    </p>
    <AircxNativeResults
      v-if="snapshot && engine"
      :key="snapshot.token"
      :engine="engine"
      :snapshot="snapshot"
    />
  </section>
</template>
