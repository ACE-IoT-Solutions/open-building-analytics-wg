<script setup lang="ts">
import { computed, onUnmounted, ref, shallowRef } from "vue";
import type { Rule } from "../lib/content";
import { UnitaryFCUEngine, UnitaryFCUError } from "../lib/unitary-fcu/runtime";
import type { Page, Section, Snapshot } from "../lib/unitary-fcu/protocol";
import UnitaryFCUTable from "./UnitaryFCUTable.vue";
const props = defineProps<{ rule: Rule }>();
const available = computed(
  () =>
    props.rule.implementations.rust.status !== "not_implemented" &&
    Boolean(props.rule.implementations.rust.path),
);
const request = ref(""),
  error = ref(""),
  nativeError = ref(""),
  busy = ref(false);
const snapshot = shallowRef<Snapshot>();
const rows = shallowRef<Page>({ start: 0, rows: [] }),
  segments = shallowRef<Page>({ start: 0, rows: [] });
let engine: UnitaryFCUEngine | undefined;
let revision = 0;
const paging = { rows: 0, segments: 0 };
function invalidate() {
  revision++;
  paging.rows++;
  paging.segments++;
  busy.value = false;
  snapshot.value = undefined;
  rows.value = { start: 0, rows: [] };
  segments.value = { start: 0, rows: [] };
  error.value = "";
  nativeError.value = "";
  void engine?.clear().catch(() => {});
}
function clear() {
  invalidate();
  request.value = "";
  engine?.close();
  engine = undefined;
  busy.value = false;
}
async function upload(event: Event) {
  invalidate();
  request.value = "";
  const input = event.target as HTMLInputElement,
    file = input.files?.[0],
    current = revision;
  try {
    if (file) {
      const bytes = await file.arrayBuffer();
      let text: string;
      try {
        // Keep BOMs and every valid code point; never repair malformed bytes.
        text = new TextDecoder("utf-8", {
          fatal: true,
          ignoreBOM: true,
        }).decode(bytes);
      } catch {
        throw new Error("Invalid UTF-8 in the selected JSON file.");
      }
      if (current === revision) request.value = text;
    }
  } catch (failure) {
    if (current === revision) error.value = String(failure);
  }
  input.value = "";
}
async function evaluate() {
  if (!available.value) return;
  invalidate();
  const current = revision;
  busy.value = true;
  try {
    engine ??= new UnitaryFCUEngine();
    const result = await engine.evaluate(props.rule.id, request.value);
    if (current !== revision) return;
    rows.value = result.rows;
    segments.value = result.segments;
    snapshot.value = result;
  } catch (failure) {
    if (current === revision) {
      error.value = String(failure);
      nativeError.value =
        failure instanceof UnitaryFCUError ? (failure.nativeJson ?? "") : "";
    }
  } finally {
    if (current === revision) busy.value = false;
  }
}
async function read(section: Section, start: number) {
  const active = snapshot.value,
    current = revision;
  if (!active || !engine) return;
  const ticket = ++paging[section];
  try {
    const page = await engine.read(active.token, section, start);
    if (
      current === revision &&
      ticket === paging[section] &&
      snapshot.value?.token === active.token
    ) {
      if (section === "rows") rows.value = page;
      else segments.value = page;
    }
  } catch (failure) {
    if (current === revision && ticket === paging[section]) {
      invalidate();
      error.value = String(failure);
    }
  }
}
function save(text: string, kind: string) {
  const url = URL.createObjectURL(
    new Blob([text], { type: "application/json" }),
  );
  const link = document.createElement("a");
  link.href = url;
  link.download = `${props.rule.id}-${kind}.json`;
  link.click();
  URL.revokeObjectURL(url);
}
async function download() {
  const active = snapshot.value,
    current = revision;
  if (!active || !engine) return;
  try {
    const result = await engine.export(active.token);
    if (current !== revision || snapshot.value?.token !== active.token) return;
    save(result.requestJson, "original-request");
    save(result.resultJson, "exact-native-response");
  } catch (failure) {
    if (current === revision) {
      invalidate();
      error.value = String(failure);
      busy.value = false;
    }
  }
}
onUnmounted(() => {
  revision++;
  engine?.close();
});
</script>
<template>
  <section class="unitary-fcu" aria-label="FCU native workspace">
    <h3>Native FCU source request</h3>
    <p>Educational reference screening logic, not commissioned controls.</p>
    <p>
      Native diagnostic profile:
      <code>oba-unitary-fcu-json-diagnostics-v1</code>. Older scientific vectors
      and complete native diagnostics have separately stated comparison scopes.
    </p>
    <p v-if="!available">
      Native Rust FCU evaluation is unavailable. Reviewed definitions and
      original worked vectors remain read-only.
    </p>
    <template v-else>
      <p>
        The <code>oba-unitary-fcu-json-v1</code> request schema defines the
        complete source contract. Supply explicit own-equipment bindings, sensor
        stations, geometry and required context; this workspace does not infer
        eligibility. Role units and measurement windows retain their declared
        meaning. Display unit preferences do not rewrite the raw request.
      </p>
      <p>
        Requests stay local. Original JSON and numeric text reach Rust
        unchanged. Edit the complete request, including its parameters, then
        evaluate the whole history again.
      </p>
      <label
        >Local FCU JSON file<input
          type="file"
          accept="application/json,.json"
          @change="upload"
      /></label>
      <label
        >Original FCU request JSON<textarea
          v-model="request"
          rows="12"
          wrap="off"
          spellcheck="false"
          @input="
            invalidate();
            busy = false;
          "
        />
      </label>
      <button :disabled="busy || !request" @click="evaluate">
        Evaluate native FCU
      </button>
      <button :disabled="!snapshot" @click="download">
        Download original request and exact native response
      </button>
      <button @click="clear">Clear FCU session</button>
      <p v-if="busy" role="status">Evaluating the complete native history…</p>
      <p v-if="error" role="alert">{{ error }}</p>
      <button
        v-if="nativeError"
        @click="save(nativeError, 'exact-native-refusal')"
      >
        Download exact native refusal
      </button>
      <section
        v-if="snapshot"
        aria-label="Complete native FCU result"
        :data-token="snapshot.token"
      >
        <dl>
          <template v-for="(value, key) in snapshot.metadata" :key="key"
            ><dt>{{ key }}</dt>
            <dd>
              <code>{{ value }}</code>
            </dd></template
          >
        </dl>
        <h4>Native summary</h4>
        <dl>
          <template v-for="(value, key) in snapshot.summary" :key="key"
            ><dt>{{ key }}</dt>
            <dd>
              <code>{{ value === null ? "null" : value }}</code>
            </dd></template
          >
        </dl>
        <UnitaryFCUTable
          title="Native observation rows"
          :fields="snapshot.rowFields"
          :page="rows"
          :count="snapshot.rowCount"
          @read="read('rows', $event)"
        />
        <UnitaryFCUTable
          title="Native held segments"
          :fields="snapshot.segmentFields"
          :page="segments"
          :count="snapshot.segmentCount"
          @read="read('segments', $event)"
        />
      </section>
    </template>
  </section>
</template>
<style scoped lang="scss">
.unitary-fcu {
  max-width: 100%;
  min-width: 0;
}
textarea {
  box-sizing: border-box;
  display: block;
  width: 100%;
  font-family: monospace;
  white-space: pre;
  overflow-wrap: normal;
  overflow: auto;
}
input[type="file"] {
  max-width: 100%;
}
label {
  display: block;
  margin-block: 0.75rem;
}
dl {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 2fr);
  gap: 0.25rem 1rem;
}
dt,
dd {
  margin: 0;
  overflow-wrap: anywhere;
}
button {
  margin-inline-end: 0.5rem;
  margin-block-end: 0.5rem;
}
</style>
