<script setup lang="ts">
import type { Rule } from "../lib/content";
import { useResetTrim } from "../lib/resetTrim/useWorkspace";
import ResetTrimResults from "./ResetTrimResults.vue";
const props = defineProps<{ rule: Rule }>();
const {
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
} = useResetTrim(props.rule);
</script>
<template>
  <section id="reset-trim-workspace" aria-label="Native RESET/TRIM workspace">
    <h3>Native retrospective RESET/TRIM batch</h3>
    <p>
      Educational source SQL screening, not commissioned controls or a
      healthy-equipment certificate. This fixed PostgreSQL profile does not
      claim pandas equivalence. Supply your own qualified AHU measurements and
      derived request count; no sensor substitution, VAV aggregation or topology
      is inferred.
    </p>
    <p>
      Local JSON stays in browser memory. Native assets load before local
      ingress; no evidence locator or history is fetched or sent. Clear or leave
      releases the request and worker. Download is explicit.
    </p>
    <p role="status">
      {{
        ready
          ? "Actual native WASM is available."
          : "Native availability is being checked; unavailable cards remain read-only."
      }}
    </p>
    <label
      >Literal composite example<select v-model="selected" @change="changed">
        <option
          v-for="v in rule.resetTrimVectors || []"
          :key="v.case.case_id"
          :value="v.case.case_id"
        >
          {{ v.case.case_id }} · {{ v.case.kind }}
        </option>
      </select></label
    >
    <button :disabled="!ready" @click="load">
      Load literal request and evaluate natively
    </button>
    <label
      >Caller-owned JSON request file<input
        type="file"
        accept=".json,application/json"
        :disabled="!ready"
        @change="upload"
    /></label>
    <label
      >Original raw JSON request<textarea
        v-model="request"
        rows="15"
        wrap="off"
        spellcheck="false"
        @input="changed"
      />
    </label>
    <p>
      This editor retains your original source. Controls below apply explicit
      overrides to the full request sent natively. Calendar strings, equipment
      labels, role JSON kinds and number lexemes remain caller-owned. Extra
      admitted sentinel roles stay unused. SQL NULL is JSON null. Editing
      invalidates prior results and export. Long lines scroll horizontally;
      original line breaks are retained.
    </p>
    <p v-if="!overrideEntries.length">No control overrides are applied.</p>
    <div v-else aria-label="Applied control overrides">
      <p>
        Native evaluation uses this original source with these literal
        overrides:
      </p>
      <ul>
        <li v-for="[name, token] in overrideEntries" :key="name">
          <code>{{ name }}</code>: <code>{{ token }}</code>
        </li>
      </ul>
    </div>
    <button :disabled="!ready || !request || busy" @click="downloadEffective">
      Download effective request JSON
    </button>
    <button :disabled="!overrideEntries.length || busy" @click="applyEffective">
      Apply effective request to editor
    </button>
    <button :disabled="!overrideEntries.length || busy" @click="clearOverrides">
      Clear control overrides and evaluate original source
    </button>
    <p>
      Applying the effective request replaces the editor only on this explicit
      action, clears overrides and invalidates results. Evaluate again
      afterward. Editing the original source, selecting an example, uploading or
      clearing also clears overrides and invalidates previous results and
      exports.
    </p>
    <fieldset :disabled="!ready || !request">
      <legend>Explicit poll cadence and source tuner controls</legend>
      <label
        >Explicit poll_seconds (s; separate request field)<input
          id="reset-trim-poll"
          type="number"
          min="1"
          step="any"
          :value="poll()"
          @input="
            edit('poll_seconds', ($event.target as HTMLInputElement).value)
          "
      /></label>
      <label v-for="parameter in rule.parameters" :key="parameter.name"
        >{{ parameter.label }} · {{ parameter.name }} ({{
          parameter.unit
        }})<input
          :id="`reset-trim-${parameter.name}`"
          type="number"
          :min="parameter.min ?? undefined"
          :max="parameter.max ?? undefined"
          step="any"
          :value="value(parameter.name)"
          @input="
            edit(parameter.name, ($event.target as HTMLInputElement).value)
          "
        /><small>{{ parameter.description }}</small></label
      >
    </fieldset>
    <p>
      confirm_min remains minutes. All controls use their declared source units
      and continuous values; the native renderer owns validation and conversion.
      Changing a control folds the entire original request again. Rapid edits
      coalesce; assessed results are never cached.
    </p>
    <button :disabled="!ready || busy" @click="submit">
      {{
        busy ? "Evaluating full native batch…" : "Evaluate native RESET/TRIM"
      }}
    </button>
    <button :disabled="(!snapshot && !nativeJson) || busy" @click="download">
      Download exact native response JSON
    </button>
    <button @click="clear">Clear RESET/TRIM session</button>
    <p v-if="error" role="alert">{{ error }}</p>
    <pre v-if="nativeJson" tabindex="0" aria-label="Exact native error JSON">{{
      nativeJson
    }}</pre>
    <ResetTrimResults
      v-if="engine"
      :snapshot="snapshot"
      :engine="engine"
      :busy="busy"
    />
  </section>
</template>
<style scoped lang="scss">
section {
  max-width: 100%;
  min-width: 0;
}
label {
  display: grid;
  gap: 0.3rem;
  margin-block: 0.8rem;
}
input,
select,
textarea {
  width: 100%;
  max-width: 100%;
  min-width: 0;
  box-sizing: border-box;
}
textarea {
  font-family: monospace;
}
fieldset {
  min-width: 0;
}
pre {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
button {
  margin: 0.25rem;
}
</style>
