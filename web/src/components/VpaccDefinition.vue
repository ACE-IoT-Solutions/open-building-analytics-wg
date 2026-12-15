<script setup lang="ts">
import { computed } from "vue";
import type { Rule } from "../lib/content";
const props = defineProps<{ rule: Rule }>();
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
    <div
      class="table-scroll"
      role="region"
      aria-label="VPACC terminal context"
      tabindex="0"
    >
      <svg
        viewBox="0 0 760 180"
        role="img"
        aria-label="Qualified own terminal supplies a specifically served zone. Explicit occupied truth and commissioned calibration are separate evidence inputs."
      >
        <rect x="20" y="50" width="220" height="70" rx="6" />
        <rect x="290" y="50" width="200" height="70" rx="6" />
        <rect x="540" y="50" width="200" height="70" rx="6" />
        <path d="M240 85H290M490 85H540" />
        <text x="130" y="79" text-anchor="middle">Explicit own-terminal</text>
        <text x="130" y="99" text-anchor="middle">measurement bindings</text>
        <text x="390" y="79" text-anchor="middle">Qualified terminal</text>
        <text x="390" y="99" text-anchor="middle">and thermal path</text>
        <text x="640" y="79" text-anchor="middle">Specifically served</text>
        <text x="640" y="99" text-anchor="middle">zone and active targets</text>
        <text x="380" y="153" text-anchor="middle">
          Explicit occupied truth + channel commissioning; no inferred fan proof
        </text>
      </svg>
    </div>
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
          <th>{{ role.name }}</th>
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
  svg {
    min-width: 760px;
    width: 100%;
    height: auto;
  }
  rect {
    fill: var(--oba-bg-panel);
    stroke: var(--oba-text);
  }
  path {
    stroke: var(--oba-text);
    fill: none;
    stroke-width: 2;
  }
  text {
    fill: var(--oba-text);
    font-size: 13px;
  }
  pre {
    max-height: 28rem;
    overflow: auto;
  }
}
</style>
