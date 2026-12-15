<script setup lang="ts">
import type { Rule } from "../lib/content";
import { useEconomizerWorkspace } from "../lib/economizer/useWorkspace";
import EconomizerParameters from "./EconomizerParameters.vue";
import EconomizerObservationView from "./EconomizerObservationView.vue";
const props = defineProps<{ rule: Rule }>();
const {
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
  invalidate,
  choose,
  submit,
  parametersEdited,
  parameterControl,
  loadExample,
  download,
  clear,
} = useEconomizerWorkspace(props.rule);
</script>
<template>
  <section
    id="economizer-workspace"
    class="economizer-workspace"
    aria-label="Native economizer workspace"
  >
    <h3>Qualified economizer source screen</h3>
    <p>
      Educational reference screening logic, not commissioned controls or a
      certificate of healthy equipment. Native capability availability is
      checked before input inspection. These draft cards have native Python and
      Rust batch APIs; this workspace runs Rust through WebAssembly.
    </p>
    <p>
      <a href="#requirements/economizer">Read-only economizer requirements</a>
    </p>
    <aside aria-label="Economizer CSV privacy">
      History, passive weather, bindings and results stay in browser memory.
      Compute assets load before file ingress. No evidence locator is fetched,
      no weather is requested, and no data is uploaded or persisted. Only an
      explicit download saves a result. Clear or leave this page to release the
      session.
    </aside>
    <p role="status">
      {{
        ready
          ? "Native assets ready; local ingress enabled."
          : "Native workspace unavailable or loading."
      }}
    </p>
    <label
      >Literal worked example<select
        v-model="selected"
        aria-label="Literal worked example"
        :disabled="!ready || busy"
      >
        <option
          v-for="vector in vectors"
          :key="vector.case.id"
          :value="vector.case.id"
        >
          {{ vector.case.title || vector.case.id }}
        </option>
      </select></label
    >
    <button :disabled="!ready || busy" @click="loadExample">
      Load worked example and evaluate natively
    </button>
    <p>
      {{ sourceKind
      }}<template v-if="loadedNames">
        · source files: {{ loadedNames }}</template
      >
    </p>
    <form ref="form" @submit.prevent="submit">
      <fieldset :disabled="!ready">
        <legend>Explicit caller-owned input</legend>
        <label
          >History CSV<input
            type="file"
            accept=".csv,text/csv"
            @change="choose($event)"
        /></label>
        <label
          >UTC calendar timestamp column<input
            v-model="clock"
            @input="invalidate"
        /></label>
        <label
          >Equipment identity column (optional)<input
            v-model="identity"
            @input="invalidate"
        /></label>
        <p>
          Calendar strings pass unchanged to the exact native microtick codec.
          History must be strictly increasing. Identity labels such as 01 remain
          exact. Use percent command units and Celsius temperatures; units and
          role mappings are never guessed. Optional unmapped roles stay NULL;
          mapped columns must exist.
        </p>
        <label
          >Explicit economizer binding JSON<textarea
            v-model="binding"
            rows="10"
            spellcheck="false"
            @input="invalidate"
          />
        </label>
        <p>
          Declare equipmentId, exact identity sourceRoleColumns and
          resolvedProofProvenance with role operating_status and a meaningful
          basis. Resolve one equipment explicitly; no topology or proof proxy is
          inferred.
        </p>
        <p v-if="rule.id === 'openfdd.econ-5'">
          ECON-5 also requires preheatCoilBinding: meaningful coilId and
          evidenceRef, heatingCommandRole exactly
          heating_valve_position_command, leavingAirTemperatureRole exactly
          preheat_heating_coil_outlet_air_temperature, and sameCoil boolean
          true. This is your same-coil assertion; the evidence locator is
          passive.
        </p>
        <template v-if="weatherAllowed">
          <p>
            weatherAssociation is mandatory even when weather is omitted:
            declare siteId, historyEquipmentId equal to equipmentId, and source.
            Scope the entire separate passive sidecar yourself. Native code
            handles duplicate and unsorted weather clocks, variablewise MAX and
            as-of association.
          </p>
          <label
            >Optional passive weather CSV<input
              type="file"
              accept=".csv,text/csv"
              @change="choose($event, true)"
          /></label>
          <label
            >Weather UTC calendar timestamp column<input
              v-model="weatherClock"
              @input="invalidate"
          /></label>
          <p>
            Recognized weather columns are weather_service_air_temperature and
            weather_service_air_dew_point_temperature (°C). No relative humidity
            derivation or weather service lookup occurs.
          </p>
        </template>
        <p v-else>
          Weather sidecars and weatherAssociation are forbidden for this
          condition.
        </p>
        <label
          >Parameter overrides JSON<textarea
            v-model="params"
            rows="4"
            spellcheck="false"
            @input="parametersEdited"
          />
        </label>
        <p>
          Use canonical finite numeric parameters, including confirmationSeconds
          and pollSeconds. Original JSON numeric text and signed zero are
          retained. Native parameter and binding errors take priority over
          malformed CSV.
        </p>
        <p>
          Local capacity: 64 MiB per CSV, 256 columns and 250,000 rows.
          Full-match finite ASCII numeric cells are admitted; other measurement
          cells become NULL. Raw clock and identity text are preserved.
        </p>
        <button type="submit" :disabled="busy">
          {{ busy ? "Evaluating…" : "Evaluate native economizer" }}
        </button>
      </fieldset>
    </form>
    <EconomizerParameters
      :rule="rule"
      :params="params"
      :disabled="!ready"
      @edit="parameterControl"
    />
    <button :disabled="!snapshot || busy" @click="download">
      Download exact native result JSON
    </button>
    <button @click="clear">Clear economizer session</button>
    <p v-if="error" role="alert">{{ error }}</p>
    <p v-if="!snapshot && !error" role="status">
      No current native result. Every input edit invalidates prior output and
      download.
    </p>
    <section v-if="snapshot" aria-label="Exact native economizer result">
      <h4>Native five-field result</h4>
      <p>
        <code>{{ snapshot.profileId }}</code> · {{ snapshot.count }} original
        observations
      </p>
      <p>
        Forward holds count only positive deltas ≤3600 seconds; other deltas and
        the endpoint hold zero. Confirmation can use a row's future interval. No
        EOF hold or empty timeline is fabricated.
      </p>
      <h5>summary (SI seconds)</h5>
      <dl>
        <template v-for="(value, key) in snapshot.summary" :key="key"
          ><dt>{{ key }}</dt>
          <dd>{{ value === null ? "null" : value }}</dd></template
        >
      </dl>
      <h5>sourceSummary (exact NUMERIC text)</h5>
      <p v-if="snapshot.sourceSummary === null">
        null — the empty SQL group has no source summary.
      </p>
      <dl v-else>
        <template v-for="(value, key) in snapshot.sourceSummary" :key="key"
          ><dt>{{ key }}</dt>
          <dd>{{ value === null ? "null" : value }}</dd></template
        >
      </dl>
    </section>
    <EconomizerObservationView
      v-if="engine"
      v-model:index="index"
      :rule="rule"
      :engine="engine"
      :snapshot="snapshot"
      :input-version="inputVersion"
    />
  </section>
</template>
<style scoped lang="scss">
.economizer-workspace {
  max-width: 100%;
  overflow-wrap: anywhere;
}
label {
  display: grid;
  gap: 0.3rem;
  margin-block: 0.8rem;
}
input,
textarea {
  min-width: 0;
  max-width: 100%;
  width: 100%;
  box-sizing: border-box;
}
textarea {
  font-family: monospace;
}
fieldset {
  min-width: 0;
}
button {
  margin: 0.4rem 0.4rem 0.4rem 0;
}
dd {
  margin-inline-start: 1rem;
  font-family: monospace;
}
table {
  border-collapse: collapse;
}
th,
td {
  padding: 0.4rem;
  text-align: left;
}
</style>
