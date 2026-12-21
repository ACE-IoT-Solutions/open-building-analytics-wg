<script setup lang="ts">
import { computed, onUnmounted, ref, shallowRef } from "vue";
import type { Rule } from "../lib/content";
import { ScheduleRuntimeEngine } from "../lib/schedule-runtime/runtime";
import type { Snapshot } from "../lib/schedule-runtime/protocol";
const props = defineProps<{ rule: Rule }>();
const available = computed(
  () =>
    props.rule.implementations.rust.status !== "not_implemented" &&
    Boolean(props.rule.implementations.rust.path),
);
const request = ref("");
const error = ref("");
const busy = ref(false);
// Inaccessible presentation survives edits; the active native result does not.
const currentResult = ref(false);
const snapshot = shallowRef<Snapshot>();
const rows = shallowRef<Record<string, unknown[]>>({});
const offset = ref(0);
let engine: ScheduleRuntimeEngine | undefined;
let revision = 0;
function revealStart(event: KeyboardEvent) {
  const editor = event.target as HTMLTextAreaElement;
  if (
    (event.key === "Home" || event.key === "ArrowLeft") &&
    editor.selectionStart === 0 &&
    editor.selectionEnd === 0
  )
    editor.scrollLeft = 0;
}
function invalidate() {
  revision++;
  currentResult.value = false;
  busy.value = false;
  error.value = "";
  void engine?.clear().catch(() => {});
}
function discard() {
  invalidate();
  snapshot.value = undefined;
  rows.value = {};
}
function clear() {
  discard();
  request.value = "";
  engine?.close();
  engine = undefined;
}
async function source(event: Event) {
  invalidate();
  const file = (event.target as HTMLInputElement).files?.[0];
  request.value = "";
  const current = revision;
  if (file) {
    const text = await file.text();
    if (current === revision) request.value = text;
  }
  (event.target as HTMLInputElement).value = "";
}
async function evaluate() {
  invalidate();
  const current = revision;
  busy.value = true;
  try {
    engine ??= new ScheduleRuntimeEngine();
    const result = await engine.evaluate(props.rule.id, request.value);
    if (current !== revision) return;
    const view = await engine.read(result.token, 0);
    if (current === revision) {
      snapshot.value = result;
      rows.value = view;
      offset.value = 0;
      currentResult.value = true;
    }
  } catch (failure) {
    if (current === revision) {
      discard();
      error.value = String(failure);
    }
  } finally {
    if (current === revision) busy.value = false;
  }
}
async function page(next: number) {
  const active = snapshot.value;
  const current = revision;
  if (!currentResult.value || !active || !engine) return;
  try {
    const result = await engine.read(active.token, next);
    if (current === revision) {
      rows.value = result;
      offset.value = next;
    }
  } catch (failure) {
    if (current === revision) {
      discard();
      error.value = String(failure);
    }
  }
}
async function download() {
  if (!currentResult.value || !snapshot.value || !engine) return;
  const current = revision;
  try {
    const result = await engine.export(snapshot.value.token);
    if (current !== revision) return;
    for (const [name, text] of Object.entries(result)) {
      const url = URL.createObjectURL(
        new Blob([text], { type: "application/json" }),
      );
      const link = document.createElement("a");
      link.href = url;
      link.download = `${props.rule.id}-${name}.json`;
      link.click();
      URL.revokeObjectURL(url);
    }
  } catch (failure) {
    if (current === revision) {
      discard();
      error.value = String(failure);
    }
  }
}
onUnmounted(() => {
  revision++;
  engine?.close();
});
</script>
<template>
  <section
    class="schedule-runtime"
    aria-label="Schedule runtime native workspace"
  >
    <h3>Original source schedule/runtime request</h3>
    <p>Educational reference screening logic, not commissioned controls.</p>
    <p>
      Local JSON ingestion only. No network receiver or provenance fetching is
      provided. Raw JSON retains the original source wire units and numeric
      text. SI card role units do not relabel source kW values as W. Display
      unit controls do not alter this request.
    </p>
    <p v-if="!available">
      Native Rust evaluation is unavailable. Source definitions and vectors
      remain read-only.
    </p>
    <template v-else>
      <label
        >Original pinned source example
        <select
          aria-label="Original pinned source example"
          @change="
            invalidate();
            request =
              rule.scheduleRuntimePresentation?.vectors[
                Number(($event.target as HTMLSelectElement).value)
              ]?.requestJson ?? '';
          "
        >
          <option value="">Choose a literal request</option>
          <option
            v-for="(vector, index) in rule.scheduleRuntimePresentation?.vectors"
            :key="vector.id"
            :value="index"
          >
            {{ vector.id }}
          </option>
        </select>
      </label>
      <label
        >Local source JSON
        <input type="file" accept="application/json,.json" @change="source"
      /></label>
      <label
        >Complete source request, including parameters
        <textarea
          v-model="request"
          rows="12"
          wrap="off"
          spellcheck="false"
          @input="invalidate"
          @keyup="revealStart"
        />
      </label>
      <p>
        Changing any parameter or input releases the previous native result.
        Evaluate again to run the complete request.
      </p>
      <button :disabled="busy || !request" @click="evaluate">
        Evaluate in native WASM
      </button>
      <button @click="clear">Clear local data</button>
      <p role="status">{{ busy ? "Evaluating native batch…" : error }}</p>
      <section
        v-if="snapshot"
        :class="{ 'pending-presentation': !currentResult }"
        :inert="!currentResult"
        :aria-hidden="!currentResult"
        aria-label="Native schedule runtime result"
      >
        <p>
          {{ snapshot.profile }} · {{ snapshot.ruleId }} ·
          {{ snapshot.equipmentId }}
        </p>
        <h4>Native summary</h4>
        <pre>{{ JSON.stringify(snapshot.summary, null, 2) }}</pre>
        <button :disabled="!currentResult" @click="download">
          Export exact full request and native response
        </button>
        <p>
          Showing at most 200 of {{ snapshot.count }} rows. Numeric cells are
          display approximations; exact full numeric lexemes are retained in
          export.
        </p>
        <button
          :disabled="!currentResult || offset === 0"
          @click="page(Math.max(0, offset - 200))"
        >
          Previous rows
        </button>
        <button
          :disabled="!currentResult || offset + 200 >= snapshot.count"
          @click="page(offset + 200)"
        >
          Next rows
        </button>
        <div
          class="table-scroll"
          role="region"
          aria-label="Native trace fields"
          tabindex="0"
        >
          <table>
            <caption>
              All native trace fields, rows
              {{
                offset + 1
              }}–{{
                Math.min(offset + 200, snapshot.count)
              }}
            </caption>
            <thead>
              <tr>
                <th v-for="field in snapshot.fields" :key="field" scope="col">
                  {{ field }}
                </th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(_, index) in rows.timestampUtc" :key="index">
                <td v-for="field in snapshot.fields" :key="field">
                  {{ JSON.stringify(rows[field]?.[index]) }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </template>
  </section>
</template>
<style scoped lang="scss">
.schedule-runtime {
  .pending-presentation {
    visibility: hidden;
    pointer-events: none;
  }
  overflow-wrap: anywhere;
  label {
    display: block;
    margin-block: 1rem;
  }
  input[type="file"] {
    max-width: 100%;
  }
  textarea {
    display: block;
    width: 100%;
    max-width: 100%;
    white-space: pre;
    overflow-wrap: normal;
    overflow: auto;
    font: inherit;
  }
  pre {
    white-space: pre-wrap;
  }
  button {
    margin: 0.25rem;
  }
  .table-scroll {
    max-width: 100%;
    overflow: auto;
  }
  th,
  td {
    padding: 0.5rem;
    text-align: left;
  }
}
</style>
