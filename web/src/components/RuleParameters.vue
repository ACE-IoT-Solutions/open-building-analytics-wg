<script setup lang="ts">
import type { Rule } from "../lib/content";
import UnitValue from "./UnitValue.vue";
defineProps<{ rule: Rule; imperial: boolean; highlighted: string }>();
</script>
<template>
  <h2>Parameters</h2>
  <p v-if="'resetTrim' in rule.pipeline">
    This source profile retains declared tuner units, including confirm_min
    minutes and RESET slope percent. Poll cadence is a separate request field;
    display units do not change the raw request.
  </p>
  <p v-else-if="'chilledWaterLowDelta' in rule.pipeline">
    SI teaching defaults differ from raw source-tuner-v1 names/minutes. Display
    preferences never rewrite raw inputs or decimal outputs.
  </p>
  <p v-else-if="'minimumOutdoorAir' in rule.pipeline">
    This profile retains the source units declared in its full request. Display
    preferences do not rewrite inputs or exact decimal outputs.
  </p>
  <p v-else>
    Display units can change. Evaluation always uses canonical SI values.
  </p>
  <div
    class="table-scroll"
    tabindex="0"
    role="region"
    aria-label="Parameter defaults and bounds"
  >
    <table>
      <thead>
        <tr>
          <th>Parameter</th>
          <th>Default</th>
          <th>Range (SI)</th>
          <th>Source</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="parameter in rule.parameters"
          :key="parameter.name"
          :class="{ 'point-highlighted': highlighted === parameter.name }"
        >
          <td>
            {{ parameter.name }}
            <p>{{ parameter.description }}</p>
          </td>
          <td>
            <span v-if="parameter.default === null"
              >Commissioning required</span
            >
            <UnitValue
              v-else
              :value="parameter.default"
              :unit="parameter.unit"
              :imperial="imperial"
            />
          </td>
          <td>{{ parameter.min }}–{{ parameter.max }}</td>
          <td>{{ parameter.defaultSource }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
