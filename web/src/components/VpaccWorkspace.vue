<script setup lang="ts">
import { computed } from "vue";
import type { Rule } from "../lib/content";
import { useVpaccWorkspace } from "../lib/vpacc/useWorkspace";
import VpaccResults from "./VpaccResults.vue";
const props = defineProps<{ rule: Rule }>();
const {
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
  invalidate,
  submit,
  parametersEdited,
  coverage,
  load,
  choose,
  download,
  clear,
} = useVpaccWorkspace(props.rule);
const floor = computed(() => {
  try {
    const value = JSON.parse(params.value);
    if (!Object.hasOwn(value, "coverageFloor")) return 0;
    return typeof value.coverageFloor === "number" ? value.coverageFloor : "";
  } catch {
    return "";
  }
});
</script>
<template>
  <section
    id="vpacc-workspace"
    class="vpacc-workspace"
    aria-label="Native commissioned VPACC workspace"
  >
    <h3>Native signed CUSUM workspace</h3>
    <p>
      Educational reference screening, not commissioned controls or a health
      certificate. Every evaluation starts a fresh native batch. Occupied truth,
      structure, thermal path and calibration are explicit caller assertions; no
      baseline is fitted from these observations.
    </p>
    <aside aria-label="VPACC privacy">
      Inputs, bindings and results stay in browser memory. Native assets load
      before local file ingress. No evidence locator is fetched, no analytics is
      sent, and nothing is saved except an explicit download. Clear or leave to
      release this session.
    </aside>
    <p role="status">
      {{
        ready
          ? "Native assets ready; exact local batches enabled."
          : "Loading or unavailable native VPACC assets."
      }}
    </p>
    <label
      >Scoped educational hand preset<select
        v-model="selected"
        aria-label="Scoped educational hand preset"
        :disabled="!ready || busy"
      >
        <option
          v-for="vector in rule.vectors"
          :key="vector.case.id"
          :value="vector.case.id"
        >
          {{ vector.case.title || vector.case.id }}
        </option>
      </select></label
    >
    <button :disabled="!ready || busy" @click="load">
      Load hand preset and evaluate natively
    </button>
    <p>{{ scope }}</p>
    <form ref="form" @submit.prevent="submit">
      <fieldset :disabled="!ready">
        <legend>Explicit commissioned channel and history</legend>
        <label
          >History representation<select
            v-model="mode"
            aria-label="History representation"
            @change="invalidate"
          >
            <option value="json">
              Typed JSON frame (preserves cell types)
            </option>
            <option value="csv">Caller canonical SI CSV</option>
          </select></label
        >
        <label v-if="mode === 'csv'"
          >Local VPACC CSV<input
            type="file"
            accept=".csv,text/csv"
            @change="choose"
        /></label>
        <label v-else
          >Original typed frame JSON<textarea
            v-model="frame"
            rows="7"
            spellcheck="false"
            @input="invalidate"
          />
        </label>
        <p>
          Raw UTC calendar strings and exact equipment labels stay unchanged.
          Native clocks use a first-row-anchored60-second grid, including
          fractional origins and calendar years0001–9999. No rounding,
          resampling, streaming state or trailing hold is added.
        </p>
        <p>
          CSV requires timestamp_utc, equipment_id and exact canonical role
          headers. Boolean occupancy admits only true/false; numeric-zero-one is
          separately declared. Invalid numeric measurement text becomes missing.
          Typed JSON text stays text: the string-0 command fixture never borrows
          CSV conversion. CSV limits:64MiB/250000rows/256columns.
        </p>
        <label
          >Explicit structural, thermal and calibration binding JSON<textarea
            v-model="binding"
            rows="12"
            spellcheck="false"
            @input="invalidate"
          />
        </label>
        <p>
          Declare exact hardware, pressure independence or usable heating, and
          reheat/discharge sensing as applicable. Reheat requires its qualified
          own air path or named serving-AHU approximation. Commissioned mu,
          sigma, kPlus/kMinus and hPlus/hMinus have no universal defaults.
          Presets carry labelled toy values only. Calibration identity, SI
          quantity/unit,60-second cadence and provenance must match. Structural
          false omits the channel before conditional calibration/frame use.
        </p>
        <label
          >Reporting parameter overrides JSON<textarea
            v-model="params"
            rows="3"
            spellcheck="false"
            @input="parametersEdited"
          />
        </label>
        <label
          >Coverage reporting floor<input
            id="vpacc-coverage-floor"
            type="number"
            min="0"
            max="1"
            step="any"
            :value="floor"
            @input="coverage(($event.target as HTMLInputElement).value)"
        /></label>
        <p>
          coverageFloor is the only reporting parameter, not calibration or an
          alarm threshold. Changing it reevaluates the full history natively.
          Binding/frame edits invalidate output and require explicit evaluation.
        </p>
        <button type="submit" :disabled="busy">
          {{
            busy ? "Evaluating full native history…" : "Evaluate native VPACC"
          }}
        </button>
      </fieldset>
    </form>
    <button :disabled="!snapshot || busy" @click="download">
      Download full rich native VPACC JSON</button
    ><button @click="clear">Clear VPACC session</button>
    <p v-if="error" role="alert">{{ error }}</p>
    <p v-if="!snapshot && !error" role="status">
      No current rich native result. Every edit invalidates prior output and
      export.
    </p>
    <VpaccResults
      v-if="engine"
      v-model:index="index"
      :engine="engine"
      :snapshot="snapshot"
      :input-version="inputVersion"
    />
  </section>
</template>
<style scoped lang="scss">
.vpacc-workspace {
  max-width: 100%;
  overflow-wrap: anywhere;
}
fieldset {
  min-width: 0;
}
label {
  display: grid;
  gap: 0.3rem;
  margin-block: 0.7rem;
}
input,
select,
textarea {
  min-width: 0;
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
}
textarea {
  font-family: monospace;
}
button {
  margin: 0.4rem 0.4rem 0.4rem 0;
}
</style>
