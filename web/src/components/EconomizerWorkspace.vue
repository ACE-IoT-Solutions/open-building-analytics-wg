<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, shallowRef, watch } from "vue";
import type { Rule } from "../lib/content";
import { EconomizerEngine } from "../lib/economizer/runtime";
import type { Snapshot } from "../lib/economizer/protocol";
const props = defineProps<{ rule: Rule }>();
const weatherAllowed = computed(() =>
  ["openfdd.econ-3", "openfdd.econ-6"].includes(props.rule.id),
);
const binding = ref(""),
  params = ref("{}"),
  clock = ref(""),
  identity = ref(""),
  weatherClock = ref("");
const file = shallowRef<File>(),
  weatherFile = shallowRef<File>();
const snapshot = shallowRef<Snapshot>(),
  observation = shallowRef<[boolean, boolean]>();
const engine = shallowRef<EconomizerEngine>();
const ready = ref(false),
  busy = ref(false),
  error = ref("");
const index = ref(0),
  revision = ref(0);
const form = ref<HTMLFormElement>();
function invalidate() {
  revision.value++;
  snapshot.value = undefined;
  observation.value = undefined;
  error.value = "";
  void engine.value?.clear().catch(() => {});
}
function choose(event: Event, weather = false) {
  invalidate();
  const selected = (event.target as HTMLInputElement).files?.[0];
  if (weather) weatherFile.value = selected;
  else file.value = selected;
}
async function read() {
  const current = snapshot.value,
    selected = index.value;
  observation.value = undefined;
  if (!current || !engine.value || !current.count) return;
  try {
    const value = await engine.value.read(current.token, selected);
    if (snapshot.value === current && selected === index.value)
      observation.value = value;
  } catch (failure) {
    error.value = String(failure);
  }
}
watch(index, read);
async function evaluate() {
  invalidate();
  const current = revision.value;
  busy.value = true;
  try {
    if (!engine.value || !file.value)
      throw new Error("Select a qualified history CSV.");
    const active = file.value,
      weather = weatherFile.value;
    // Files are copied only into the dedicated local worker, which preflights config before CSV parsing.
    const command = {
      type: "csv" as const,
      ruleId: props.rule.id,
      clock: clock.value,
      identity: identity.value,
      bindingJson: binding.value,
      paramsJson: params.value,
      weatherClock: weatherClock.value,
      bytes: await active.arrayBuffer(),
      weatherBytes: weather ? await weather.arrayBuffer() : undefined,
    };
    if (current !== revision.value) return;
    const result = await engine.value.csv(command);
    if (current !== revision.value) return;
    snapshot.value = result;
    index.value = 0;
    await read();
  } catch (failure) {
    if (current === revision.value) error.value = String(failure);
  } finally {
    busy.value = false;
  }
}
async function download() {
  const current = snapshot.value;
  if (!current || !engine.value) return;
  try {
    const value = await engine.value.export(current.token);
    if (snapshot.value !== current) return;
    const url = URL.createObjectURL(
      new Blob([value.resultJson], { type: "application/json" }),
    );
    const link = document.createElement("a");
    link.href = url;
    link.download = `${props.rule.id}-native-result.json`;
    link.click();
    URL.revokeObjectURL(url);
  } catch (failure) {
    error.value = String(failure);
  }
}
async function start() {
  const active = new EconomizerEngine();
  engine.value = active;
  try {
    await active.boot(props.rule.id);
    if (engine.value === active) ready.value = true;
  } catch (failure) {
    if (engine.value === active) error.value = String(failure);
  }
}
function clear() {
  invalidate();
  engine.value?.close();
  ready.value = false;
  busy.value = false;
  file.value = undefined;
  weatherFile.value = undefined;
  binding.value = "";
  params.value = "{}";
  clock.value = "";
  identity.value = "";
  weatherClock.value = "";
  form.value?.reset();
  void start();
}
onMounted(start);
onUnmounted(() => {
  revision.value++;
  engine.value?.close();
  engine.value = undefined;
  file.value = undefined;
  weatherFile.value = undefined;
});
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
      checked before input inspection. These draft cards remain unavailable
      pending native admission.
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
    <form ref="form" @submit.prevent="evaluate">
      <fieldset :disabled="!ready || busy">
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
            @input="invalidate"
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
        <button type="submit">
          {{ busy ? "Evaluating…" : "Evaluate native economizer" }}
        </button>
      </fieldset>
    </form>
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
      <p>
        Raw and confirmed are Boolean observations, including the endpoint. A
        false CASE can reflect missing measurements. The table reads native
        values without a plotting clock conversion; broad UTC calendars and
        microticks are evaluated exactly.
      </p>
      <template v-if="snapshot.count">
        <label
          >Original observation index (zero based)<input
            v-model.number="index"
            type="number"
            :min="0"
            :max="snapshot.count - 1"
            step="1"
        /></label>
        <table v-if="observation">
          <caption>
            Selected native observation
          </caption>
          <thead>
            <tr>
              <th>Index</th>
              <th>raw</th>
              <th>confirmed</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>{{ index }}</td>
              <td>{{ observation[0] }}</td>
              <td>{{ observation[1] }}</td>
            </tr>
          </tbody>
        </table>
      </template>
      <p>
        No trend is plotted. The exact native arrays and nullable decimal
        strings are retained in the download.
      </p>
    </section>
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
