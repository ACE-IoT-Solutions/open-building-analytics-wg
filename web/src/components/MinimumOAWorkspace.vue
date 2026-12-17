<script setup lang="ts">
import { computed, ref, shallowRef } from "vue";
import { bindMinimumOAOwnership } from "../lib/minimum-oa/ownership";
import type { Rule } from "../lib/content";
import { MinimumOAEngine, MinimumOAError } from "../lib/minimum-oa/runtime";
import {
  available,
  envelope,
  examples,
  pinnedBytes,
  wellFormed,
  type Example,
} from "../lib/minimum-oa/presentation";
import {
  PROFILE_ID,
  type Envelope,
  type Snapshot,
} from "../lib/minimum-oa/protocol";
const props = defineProps<{ rule: Rule }>();
const declared = computed(() => available(props.rule));
const inventory = shallowRef<Example[]>([]),
  selected = ref("");
const requestText = ref(""),
  invalidBytes = ref(false),
  busy = ref(false),
  error = ref("");
const nativeJson = ref("");
const current = shallowRef<Snapshot>(),
  response = shallowRef<Envelope>();
let bytes: Uint8Array | undefined,
  engine: MinimumOAEngine | undefined,
  revision = 0;
const fields = [
  "equipment_id",
  "fault_hours",
  "covered_hours",
  "active_hours",
  "fault_pct",
] as const;
function invalidate() {
  revision++;
  current.value = undefined;
  response.value = undefined;
  nativeJson.value = "";
  busy.value = false;
  error.value = "";
  void engine?.clear().catch(() => {});
}
function display(raw: Uint8Array) {
  bytes = raw;
  try {
    requestText.value = new TextDecoder("utf-8", {
      fatal: true,
      ignoreBOM: true,
    }).decode(raw);
    invalidBytes.value = false;
  } catch {
    requestText.value = "";
    invalidBytes.value = true;
  }
}
function failed(failure: unknown, epoch: number) {
  if (epoch !== revision) return;
  error.value = String(failure);
  if (failure instanceof MinimumOAError && failure.nativeJson) {
    nativeJson.value = failure.nativeJson;
    response.value = envelope(failure.nativeJson);
  }
}
function workerInvalidated(failure: Error) {
  // Even an older stale RPC invalidates the worker's newest retained result.
  // The failed worker is terminated; recovery requires a new explicit user action.
  engine = undefined;
  revision++;
  busy.value = false;
  current.value = undefined;
  response.value = undefined;
  nativeJson.value = "";
  failed(failure, revision);
}
async function loadExamples() {
  if (!declared.value || inventory.value.length) return;
  invalidate();
  const epoch = revision;
  busy.value = true;
  try {
    engine ??= new MinimumOAEngine(workerInvalidated);
    await engine.boot(props.rule.id);
    if (epoch !== revision) return;
    const result = await fetch("./minimum-oa/index.json");
    if (!result.ok)
      throw new Error("Original OA case inventory is unavailable.");
    const rows = examples(await result.json());
    if (epoch === revision) inventory.value = rows;
  } catch (failure) {
    failed(failure, epoch);
  } finally {
    if (epoch === revision) busy.value = false;
  }
}
async function choose() {
  invalidate();
  bytes = undefined;
  requestText.value = "";
  invalidBytes.value = false;
  const row = inventory.value.find((item) => item.id === selected.value),
    epoch = revision;
  if (!row || !declared.value) return;
  busy.value = true;
  try {
    engine ??= new MinimumOAEngine(workerInvalidated);
    await engine.boot(props.rule.id);
    if (epoch !== revision) return;
    const raw = await pinnedBytes(row.request);
    if (epoch === revision) display(raw);
  } catch (failure) {
    failed(failure, epoch);
  } finally {
    if (epoch === revision) busy.value = false;
  }
}
async function upload(event: Event) {
  invalidate();
  selected.value = "";
  const input = event.target as HTMLInputElement,
    file = input.files?.[0],
    epoch = revision;
  input.value = "";
  bytes = undefined;
  requestText.value = "";
  invalidBytes.value = false;
  busy.value = true;
  try {
    if (file && declared.value) {
      engine ??= new MinimumOAEngine(workerInvalidated);
      await engine.boot(props.rule.id);
      if (epoch !== revision) return;
      const buffer = await file.arrayBuffer();
      if (epoch === revision) display(new Uint8Array(buffer));
    }
  } catch (failure) {
    failed(failure, epoch);
  } finally {
    if (epoch === revision) busy.value = false;
  }
}
function edit(event: Event) {
  invalidate();
  bytes = undefined;
  selected.value = "";
  requestText.value = (event.target as HTMLTextAreaElement).value;
}
async function evaluate() {
  if (!declared.value) return;
  invalidate();
  const epoch = revision;
  busy.value = true;
  try {
    engine ??= new MinimumOAEngine(workerInvalidated);
    await engine.boot(props.rule.id);
    if (epoch !== revision) return;
    const result = await engine.evaluate(
      props.rule.id,
      bytes ?? requestText.value,
    );
    const view = envelope(result.resultJson);
    if (epoch === revision) {
      current.value = result;
      response.value = view;
      nativeJson.value = result.resultJson;
    }
  } catch (failure) {
    if (epoch === revision) {
      current.value = undefined;
      response.value = undefined;
      failed(failure, epoch);
    }
  } finally {
    if (epoch === revision) busy.value = false;
  }
}
function download(name: string, value: string | Uint8Array) {
  if (typeof value === "string" && !wellFormed(value))
    throw new Error(
      "This text has an unpaired UTF-16 unit and has no exact UTF-8 download.",
    );
  const part = typeof value === "string" ? value : new Uint8Array(value).buffer;
  const url = URL.createObjectURL(
    new Blob([part], { type: "application/json" }),
  );
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.click();
  URL.revokeObjectURL(url);
}
async function exportResult(kind: "request" | "response") {
  if (!current.value?.token || !engine) return;
  const epoch = revision;
  try {
    const result = await engine.export(current.value.token);
    if (epoch === revision)
      download(
        `oa1-${kind}.json`,
        kind === "request" ? result.request : result.resultJson,
      );
  } catch (failure) {
    if (epoch === revision) {
      invalidate();
      error.value = String(failure);
    }
  }
}
function clear() {
  invalidate();
  engine?.close();
  engine = undefined;
  bytes = undefined;
  requestText.value = "";
  invalidBytes.value = false;
  selected.value = "";
}
// RulePage keys this workspace by rule ID; also release on in-place card replacement.
bindMinimumOAOwnership(
  () => props.rule,
  () => declared.value,
  () => {
    clear();
    inventory.value = [];
  },
);
</script>
<template>
  <section aria-label="Outdoor-air aggregate native example">
    <h2>Outdoor-air aggregate example · Level 1</h2>
    <p>
      <code>{{ PROFILE_ID }}</code> evaluates one qualified equipment history
      and returns the complete source aggregate or refusal. Hours and percentage
      retain exact decimal text.
    </p>
    <p>
      Profile availability and Level 1 evidence are separate from the global
      implementation table. See the
      <a href="#conformance">aggregate profile evidence</a>. This educational
      screen requires independent commissioning and field validation.
    </p>
    <p v-if="!declared">
      This card has no available Rust aggregate profile. Original source and
      evidence remain available in the implementation table.
    </p>
    <template v-else>
      <button :disabled="busy" @click="loadExamples">
        Load 101 original hand cases
      </button>
      <label
        >Original case
        <select
          v-model="selected"
          :disabled="!inventory.length || busy"
          @change="choose"
        >
          <option value="">Choose a complete request</option>
          <option v-for="row in inventory" :key="row.id" :value="row.id">
            {{ row.id }} · {{ row.kind }}
          </option>
        </select>
      </label>
      <p v-if="inventory.length">
        101 is the source membership count. Current vector evidence is recorded
        separately in the aggregate profile table.
      </p>
      <details v-if="inventory.length">
        <summary>Original case and expected-response downloads</summary>
        <ul>
          <li v-for="row in inventory" :key="row.id">
            {{ row.id }}: <a :href="row.case.url" download>Case authority</a> ·
            <a :href="row.request.url" download>Original request</a> ·
            <a :href="row.expected.url" download
              >Independent expected envelope</a
            >
          </li>
        </ul>
      </details>
      <label
        >Upload an exact UTF-8 JSON request
        <input
          type="file"
          accept=".json,application/json"
          :disabled="busy"
          @change="upload"
      /></label>
      <label
        >Complete request JSON<textarea
          :value="requestText"
          :disabled="invalidBytes || busy"
          rows="12"
          spellcheck="false"
          @input="edit"
        />
      </label>
      <p v-if="invalidBytes">
        The uploaded bytes cannot be displayed as UTF-8. They are retained
        unchanged for the native syntax refusal.
      </p>
      <div class="actions">
        <button :disabled="busy" @click="evaluate">Evaluate aggregate</button
        ><button @click="clear">Clear request and result</button>
      </div>
      <p v-if="busy" role="status">Evaluating the complete native request…</p>
      <p v-if="error" role="alert">{{ error }}</p>
      <template v-if="response">
        <h3>
          {{
            "error" in response ? "Native refusal envelope" : "Native aggregate"
          }}
        </h3>
        <p v-if="'aggregate' in response && response.aggregate === null">
          No source aggregate group was produced.
        </p>
        <div
          v-if="'aggregate' in response && response.aggregate"
          class="table-scroll"
          tabindex="0"
          role="region"
          aria-label="Exact source aggregate values"
        >
          <table>
            <caption>
              Exact source text; hours for *_hours, percent for fault_pct
            </caption>
            <tbody>
              <tr v-for="field in fields" :key="field">
                <th scope="row">{{ field }}</th>
                <td>
                  {{
                    response.aggregate[field] === null
                      ? "NULL"
                      : response.aggregate[field]
                  }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <pre>{{ nativeJson }}</pre>
        <button
          v-if="nativeJson && !current?.token"
          @click="download('oa1-native-refusal.json', nativeJson)"
        >
          Download native refusal
        </button>
        <div v-if="current?.token" class="actions">
          <button @click="exportResult('request')">
            Download exact request</button
          ><button @click="exportResult('response')">
            Download native response
          </button>
        </div>
      </template>
    </template>
  </section>
</template>
<style scoped lang="scss">
label {
  display: block;
  margin-block: 1rem;
}
select,
textarea {
  display: block;
  width: 100%;
  margin-block-start: 0.4rem;
}
textarea,
pre {
  font-family: var(--font-mono, monospace);
}
pre {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
.actions {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
  margin-block: 1rem;
}
td {
  overflow-wrap: anywhere;
}
.table-scroll:focus-visible {
  outline: 3px solid var(--oba-brand-cyan);
}
</style>
