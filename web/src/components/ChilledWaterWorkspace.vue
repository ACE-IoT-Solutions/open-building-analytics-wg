<script setup lang="ts">
import type { Rule } from "../lib/content";
import ChilledWaterNativeResult from "./ChilledWaterNativeResult.vue";
import { useChilledWaterWorkspace } from "../lib/chilled-water/useWorkspace";
const props = defineProps<{ rule: Rule }>();
const {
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
  downloadRefusal,
} = useChilledWaterWorkspace(() => props.rule);
function input(event: Event) {
  edit((event.target as HTMLTextAreaElement).value);
}
function file(event: Event) {
  const input = event.target as HTMLInputElement;
  const selected = input.files?.[0];
  input.value = "";
  void upload(selected);
}
</script>
<template>
  <section
    class="chw-workspace"
    aria-labelledby="chw-example-heading"
    :aria-busy="busy"
  >
    <h2 id="chw-example-heading">
      Chilled-water native aggregate example · Level 1
    </h2>
    <p>
      Rust evaluates the entire original request in a local WASM worker. Results
      retain exact source decimal text and separate physical equipment IDs from
      nullable source keys. This educational reference screens historical data;
      it is not commissioned control logic. No uploaded data is sent to a
      receiver.
    </p>
    <p>
      <a href="./spec/chw-low-delta/v1/README.md"
        >v1 registration (initial availability)</a
      >
      ·
      <a href="./spec/chw-low-delta/v1/request.schema.json" download
        >Request schema</a
      >
      ·
      <a href="./spec/chw-low-delta/v1/response.schema.json" download
        >Response schema</a
      >
      ·
      <a href="./spec/chw-low-delta/v1/diagnostic.schema.json" download
        >Diagnostics</a
      >
    </p>
    <p v-if="!declared" role="status">
      This card has no available Rust aggregate profile. Literal source examples
      and their downloads remain available below.
    </p>
    <template v-else>
      <p>
        This card declares an available Rust aggregate profile at Level 1;
        global sample-state interfaces remain unavailable. The compiled profile
        is checked before loading case or file bytes. Source tuner requests and
        explicit SI requests keep their declared units and bindings; these
        controls do not insert teaching defaults or convert data.
      </p>
      <div class="actions">
        <button :disabled="busy" @click="loadExamples">
          Load original 66 cases
        </button>
        <label
          >Source case
          <select
            v-model="selected"
            :disabled="!inventory.length"
            @change="choose"
          >
            <option value="">Choose a literal case</option>
            <option v-for="item in inventory" :key="item.id" :value="item.id">
              {{ item.id }} ({{ item.kind }})
            </option>
          </select>
        </label>
        <label
          >Complete JSON request file
          <input type="file" accept=".json,application/json" @change="file" />
        </label>
      </div>
      <label for="chw-raw-request">Complete raw JSON request</label>
      <textarea
        id="chw-raw-request"
        :value="text"
        wrap="off"
        spellcheck="false"
        aria-describedby="chw-byte-mode"
        @input="input"
      />
      <p id="chw-byte-mode">
        <template v-if="invalidBytes">
          The file is not valid UTF-8. Its original bytes are retained for
          native refusal; the editor does not substitute replacement characters.
        </template>
        <template v-else-if="originalBytes">
          Original file or case bytes are retained. Editing starts a new text
          request.
        </template>
        <template v-else
          >Editor text is passed unchanged; no JavaScript JSON parsing or
          rewriting.</template
        >
      </p>
      <div class="actions">
        <button :disabled="busy" @click="evaluate">Evaluate aggregate</button>
        <button @click="clear">Clear request and result</button>
      </div>
    </template>
    <p role="status" aria-live="polite">
      {{
        busy
          ? "Working locally…"
          : snapshot
            ? "Complete native result ready."
            : "No current native result."
      }}
    </p>
    <p v-if="error" role="alert">{{ error }}</p>
    <ChilledWaterNativeResult
      :snapshot="snapshot"
      :view="view"
      :refusal="refusal"
      :busy="busy"
      @page="page"
      @export-result="exportResult"
    />
    <pre v-if="nativeJson" class="chw-native-refusal">{{ nativeJson }}</pre>
    <button v-if="nativeJson && !snapshot" @click="downloadRefusal">
      Download native refusal
    </button>
  </section>
</template>
<style scoped lang="scss" src="../styles/chilled-water-workspace.scss" />
