<script setup lang="ts">
import { ref, shallowRef, watch } from "vue";
import {
  collections,
  type AircxCollection,
  type AircxSnapshot,
} from "../lib/aircx/protocol";
import type { AircxEngine } from "../lib/aircx/runtime";
import { exactJson } from "../lib/aircx/transport";
const props = defineProps<{ engine: AircxEngine; snapshot: AircxSnapshot }>();
const selected = ref<AircxCollection>("completedRecords");
const index = ref(0),
  error = ref("");
const record = shallowRef<unknown>(null);
let revision = 0;
watch(
  () => [props.snapshot.token, selected.value, index.value],
  async () => {
    const current = ++revision;
    record.value = null;
    error.value = "";
    if (!props.snapshot.counts[selected.value]) return;
    if (index.value >= props.snapshot.counts[selected.value]) {
      index.value = 0;
      return;
    }
    try {
      const value = await props.engine.read(
        props.snapshot.token,
        selected.value,
        index.value,
      );
      if (revision === current) record.value = value;
    } catch (failure) {
      if (revision === current) error.value = String(failure);
    }
  },
  { immediate: true },
);
</script>
<template>
  <section aria-label="Actual native completed-window result">
    <h3>Native completed-window snapshot</h3>
    <p>
      Native policy: <code>{{ snapshot.profileId }}</code>
    </p>
    <p>
      {{ snapshot.conditionId }} · {{ snapshot.groupId }} ·
      {{ snapshot.equipmentId }} · {{ snapshot.inputCount }} original
      observations
    </p>
    <p>
      This is the native ten-field result. It has no raw/confirmed series or
      fault-duration summary. No completed record at EOF is manufactured.
    </p>
    <label
      >Native result collection
      <select v-model="selected" @change="index = 0">
        <option v-for="key in collections" :key="key" :value="key">
          {{ key }} ({{ snapshot.counts[key] }})
        </option>
      </select>
    </label>
    <template v-if="snapshot.counts[selected]">
      <label
        >Native record index
        <input
          v-model.number="index"
          type="number"
          min="0"
          :max="snapshot.counts[selected] - 1"
          step="1"
        />
      </label>
      <p>
        Original collection order; index {{ index }} of
        {{ snapshot.counts[selected] }} entries. Source units, qualification,
        companions and decimal microseconds are preserved.
      </p>
      <pre tabindex="0" role="region" aria-label="Selected native C6 record">{{
        exactJson(record, 2)
      }}</pre>
    </template>
    <p v-else>
      No entries in this native collection. This is not an inferred pass.
    </p>
    <p v-if="error" role="alert">{{ error }}</p>
    <details>
      <summary>
        Native resolved parameter evidence and exact source-wire values
      </summary>
      <pre
        tabindex="0"
        role="region"
        aria-label="Native C6 parameter evidence"
        >{{ exactJson(snapshot.parameterEvidence, 2) }}</pre>
    </details>
  </section>
</template>
