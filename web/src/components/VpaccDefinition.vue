<script setup lang="ts">
import { computed, ref } from "vue";
import type { Rule } from "../lib/content";
import TerminalSchematic from "./TerminalSchematic.vue";
const props = withDefaults(
  defineProps<{ rule: Rule; highlighted?: string }>(),
  {
    highlighted: "",
  },
);
const selectedRole = ref("");
const activeRole = computed(() => selectedRole.value || props.highlighted);
const binding = computed(() => {
  const example = props.rule.vectors.find(
    (item) => item.case.id === props.rule.workedExample,
  );
  return example && "vpaccBinding" in example.case
    ? example.case.vpaccBinding
    : null;
});
</script>
<template>
  <section class="vpacc-definition">
    <p>
      Bind the declared terminal and its served zone explicitly. Occupied truth
      is a controller binding, not an AHU fan, schedule, command or
      people-presence inference. Each structurally available channel needs its
      own commissioned signed-error distribution.
    </p>
    <TerminalSchematic
      :roles="rule.figureData.equipment.highlightRoles"
      :text-alternative="rule.figureData.equipment.textAlternative"
      :highlighted="activeRole"
    />
    <p v-if="rule.id === 'vpacc.airflow'">
      The airflow channel needs qualified pressure-independent tracking and its
      active terminal target. A pressure-dependent terminal omits this channel;
      it does not make an independently qualified zone channel unavailable.
    </p>
    <p v-else-if="rule.id === 'vpacc.zone-temperature'">
      This initial two-sided zone channel requires explicitly declared usable
      heating. False means structurally unavailable; an omitted declaration is
      invalid configuration. There is no silent seasonal or one-sided
      adaptation.
    </p>
    <p v-else>
      Reheat needs a position command and qualified entering/leaving air
      references for its own thermal path. A serving-AHU approximation needs
      explicit identity and path provenance; proximity never supplies a point.
      These references are not asserted exact coil ports. No discharge sensor
      means this channel is unavailable, not healthy.
    </p>
    <p>Select a role below to highlight its declared binding in the diagram.</p>
    <table>
      <caption>
        Declared canonical SI roles; commissioning remains required
      </caption>
      <thead>
        <tr>
          <th>Role</th>
          <th>Unit</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="role in rule.roles.required" :key="role.name">
          <th>
            <button
              type="button"
              :aria-pressed="selectedRole === role.name"
              @click="
                selectedRole = selectedRole === role.name ? '' : role.name
              "
            >
              {{ role.name }}
            </button>
          </th>
          <td>{{ role.unit }}</td>
        </tr>
      </tbody>
    </table>
    <details>
      <summary>
        Inspect the educational worked binding, not a production baseline
      </summary>
      <p>
        Toy calibration is explicit in this hand fixture. It is not a universal
        default and must not be fitted from assessment observations.
      </p>
      <pre>{{ JSON.stringify(binding, null, 2) }}</pre>
      <a href="./schemas/vpacc-binding.schema.json"
        >Typed commissioning schema</a
      >
      ·
      <a href="./spec/vpacc/registry.json">Read-only channel definitions</a>
    </details>
  </section>
</template>
<style scoped lang="scss">
.vpacc-definition {
  button {
    overflow-wrap: anywhere;
    text-align: left;
  }
  pre {
    max-height: 28rem;
    overflow: auto;
  }
}
</style>
