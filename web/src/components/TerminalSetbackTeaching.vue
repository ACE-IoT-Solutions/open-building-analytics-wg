<script setup lang="ts">
import type { TerminalSetbackPresentation } from "../lib/terminalSetbackPresentation";
defineProps<{ presentation: TerminalSetbackPresentation }>();
</script>
<template>
  <section aria-label="Terminal setback original observations and diagrams">
    <h2>Terminal setback Source observations</h2>
    <p>{{ presentation.readiness }}</p>
    <p>
      Global availability: {{ presentation.globalAvailability }}. Named Python
      source candidate: {{ presentation.namedAvailability }}.
      {{ presentation.qualification }}
    </p>
    <p>{{ presentation.provenance }}</p>
    <p>
      These are original-observation downloads. They do not run a browser
      evaluator or establish native result equality. See the
      <a href="#conformance">conformance page</a> for current report evidence.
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
          :width="figure.width"
          :height="figure.height"
          loading="lazy"
        />
      </div>
      <a :href="figure.url" download>Download original SVG</a>
    </figure>
    <h3>Declared tuning metadata</h3>
    <p>
      These defaults use the units shown below, with no configured minimum or
      maximum. Downloads preserve the original request values. The Python API
      uses its original parameter names, with confirm_min in minutes.
    </p>
    <dl>
      <template
        v-for="parameter in presentation.parameters"
        :key="parameter.name"
      >
        <dt>{{ parameter.label }} ({{ parameter.unit }})</dt>
        <dd>
          Default {{ parameter.default }} {{ parameter.unit }}. No configured
          minimum or maximum.
        </dd>
      </template>
    </dl>
    <section
      v-if="presentation.sourceFiles.length"
      aria-label="Named Python candidate source"
    >
      <h3>Named Python source</h3>
      <p>
        These files belong to the named Python candidate. The default SDK
        remains unavailable. Source downloads are separate from current
        qualification evidence.
      </p>
      <ul>
        <li v-for="file in presentation.sourceFiles" :key="file.path">
          <a :href="file.url" :title="`SHA256 ${file.sha256}`" download>{{
            file.name
          }}</a>
          · {{ file.bytes }} bytes
        </li>
      </ul>
      <template v-for="file in presentation.sourceFiles" :key="file.path">
        <details v-if="file.preview !== null">
          <summary>{{ file.name }} · Python source</summary>
          <div
            class="table-scroll"
            role="region"
            :aria-label="`${file.name} source code`"
            tabindex="0"
          >
            <pre><code>{{ file.preview }}</code></pre>
          </div>
        </details>
      </template>
    </section>
    <h3>Exact typed Source examples</h3>
    <p>
      Seven minimum examples use numeric occupancy with default quality enabled;
      eight supplements retain the raw-label branch and explicit five-minute
      override. Downloads retain text and missing occupancy values.
    </p>
    <ul>
      <li v-for="example in presentation.examples" :key="example.id">
        {{ example.title }} · {{ example.kind }} ·
        {{ example.minimum ? "minimum" : "supplement" }} · {{ example.epoch }}
        <span class="zone-vector-links">
          <a
            v-for="file in example.files"
            :key="file.name"
            :href="file.url"
            :title="`SHA256 ${file.sha256}`"
            download
            >{{ file.name }}</a
          >
        </span>
      </li>
    </ul>
    <p>
      <a :href="presentation.authority.url" download
        >Download immutable Source authority index</a
      >
    </p>
    <p>Educational reference screening logic, not commissioned controls.</p>
  </section>
</template>
