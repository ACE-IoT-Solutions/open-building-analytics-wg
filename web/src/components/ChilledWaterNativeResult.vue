<script setup lang="ts">
import { FIELDS, identity } from "../lib/chilled-water/presentation";
import {
  PROFILE_ID,
  RULE_ID,
  type Group,
  type NativeError,
  type Snapshot,
  type Window,
} from "../lib/chilled-water/protocol";
defineProps<{
  snapshot?: Snapshot;
  view?: Window;
  refusal?: NativeError;
  busy: boolean;
}>();
const emit = defineEmits<{
  page: [start: number];
  exportResult: [kind: "request" | "response"];
}>();
function value(group: Group, field: (typeof FIELDS)[number]): string {
  const raw = group.aggregate[field];
  return field === "equipment_id" ? identity(raw) : raw === null ? "NULL" : raw;
}
</script>
<template>
  <div class="chw-native-results">
    <div
      v-if="refusal"
      class="chw-refusal"
      aria-label="Complete native refusal"
    >
      <h3>Native refusal · no partial group result</h3>
      <dl>
        <dt>Profile</dt>
        <dd>{{ PROFILE_ID }}</dd>
        <dt>Rule</dt>
        <dd>{{ RULE_ID }}</dd>
        <dt>Code</dt>
        <dd>{{ refusal.code }}</dd>
        <dt>Path</dt>
        <dd>{{ identity(refusal.path) }}</dd>
        <dt>Message</dt>
        <dd>{{ refusal.message }}</dd>
        <template v-if="refusal.sqlState"
          ><dt>SQLSTATE</dt>
          <dd>{{ refusal.sqlState }}</dd></template
        >
      </dl>
    </div>
    <template v-if="snapshot && view">
      <p v-if="snapshot.mode === 'bound' && !snapshot.total">
        No source aggregate row was produced for physical equipment
        {{ identity(snapshot.equipmentId ?? "") }}.
      </p>
      <p v-else-if="snapshot.mode === 'batch' && !snapshot.total">
        The complete batch contains zero source groups.
      </p>
      <div
        v-if="view.groups.length"
        class="chw-result-scroll"
        role="region"
        tabindex="0"
        aria-label="All exact aggregate fields; scroll horizontally for wide values"
      >
        <table>
          <caption>
            Complete native aggregate fields · *_hours are hours; fault_pct is
            percent. IDs use JSON quotes; NULL is distinct from empty text "".
          </caption>
          <thead>
            <tr>
              <th scope="col">Physical equipment ID</th>
              <th scope="col">Source equipment key</th>
              <th v-for="field in FIELDS" :key="field" scope="col">
                {{ field }}
              </th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(group, index) in view.groups"
              :key="`${snapshot.token}:${view.start + index}`"
            >
              <td>
                <code>{{ identity(group.equipmentId) }}</code>
              </td>
              <td>
                <code>{{ identity(group.sourceEquipmentId) }}</code>
              </td>
              <td v-for="field in FIELDS" :key="field">
                <code>{{ value(group, field) }}</code>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div
        v-if="snapshot.total > 200"
        class="actions"
        aria-label="Aggregate group pages"
      >
        <button
          :disabled="busy || view.start === 0"
          @click="emit('page', Math.max(0, view.start - 200))"
        >
          Previous groups
        </button>
        <span
          >Groups {{ view.start + 1 }}–{{
            Math.min(view.start + 200, snapshot.total)
          }}
          of {{ snapshot.total }}</span
        >
        <button
          :disabled="busy || view.start + 200 >= snapshot.total"
          @click="emit('page', view.start + 200)"
        >
          Next groups
        </button>
      </div>
      <div class="actions">
        <button :disabled="busy" @click="emit('exportResult', 'request')">
          Download exact request
        </button>
        <button :disabled="busy" @click="emit('exportResult', 'response')">
          Download complete native result
        </button>
      </div>
    </template>
  </div>
</template>
<style scoped lang="scss" src="../styles/chilled-water-results.scss" />
