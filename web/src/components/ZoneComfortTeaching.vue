<script setup lang="ts">
import type { Rule } from "../lib/content";
defineProps<{ presentation: NonNullable<Rule["zoneComfortPresentation"]> }>();
</script>
<template>
  <section aria-label="Canonical zone comfort typed examples and diagrams">
    <h2>Canonical zone comfort proposal</h2>
    <p>{{ presentation.readiness }}</p>
    <p>
      The implementation notes retain an earlier source-candidate checkpoint.
      See the <a href="#conformance">conformance page</a> for current named
      Python vector evidence.
    </p>
    <p>
      Availability: {{ presentation.availability }}. These downloads preserve
      complete19 and typed sidecars; they do not run a browser evaluator.
    </p>
    <p>
      Focus a diagram and use the arrow keys to inspect it on a small screen.
    </p>
    <figure
      v-for="figure in presentation.figures"
      :key="figure.kind"
      class="zone-teaching-figure"
    >
      <figcaption>{{ figure.title }}</figcaption>
      <div
        class="zone-figure-scroll"
        role="region"
        :aria-label="figure.title"
        tabindex="0"
      >
        <img
          :src="figure.url"
          :alt="figure.alt"
          width="620"
          height="245"
          loading="lazy"
        />
      </div>
      <a :href="figure.url" download>Download original SVG · CC BY 4.0</a>
    </figure>
    <h3>Numeric tuning domain</h3>
    <p>{{ presentation.numericDomain }}</p>
    <dl>
      <template
        v-for="parameter in presentation.parameters"
        :key="parameter.name"
      >
        <dt>{{ parameter.name }} ({{ parameter.unit }})</dt>
        <dd>Default {{ parameter.default }}. {{ parameter.description }}</dd>
      </template>
    </dl>
    <p>
      Boolean configuration defaults are actual true values for require_occupied
      and require_operational_gates. Optional occupancy_schedule and zone_band
      follow the separately pinned structured contract. They are not numeric
      sliders.
    </p>
    <h3>Independent typed vectors</h3>
    <ul>
      <li v-for="example in presentation.examples" :key="example.id">
        {{ example.id }} · {{ example.kind }}
        <span class="zone-vector-links">
          <a
            v-for="file in example.files"
            :key="file.name"
            :href="file.url"
            download
            >{{ file.name }}</a
          >
        </span>
      </li>
    </ul>
    <p>Educational reference screening logic, not commissioned controls.</p>
  </section>
</template>
