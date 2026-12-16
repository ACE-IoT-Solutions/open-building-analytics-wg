<script setup lang="ts">
import UnitarySZVAVRunner from "./UnitarySZVAVRunner.vue";
import type { Rule } from "../lib/content";
defineProps<{ rule: Rule; selected: boolean }>();
const emit = defineEmits<{ select: [selected: boolean] }>();
</script>
<template>
  <section aria-label="SZVAV derived profile source examples">
    <h2>Derived-state raw profile</h2>
    <fieldset>
      <legend>SZVAV example contract</legend>
      <label
        ><input
          type="radio"
          :name="`szvav-contract-${rule.id}`"
          :checked="!selected"
          @change="emit('select', false)"
        />Legacy teaching view</label
      >
      <label
        ><input
          type="radio"
          :name="`szvav-contract-${rule.id}`"
          :checked="selected"
          @change="emit('select', true)"
        />Derived raw profile v1</label
      >
    </fieldset>
    <template v-if="selected">
      <p>
        <code>oba-unitary-szvav-json-v1</code> · derived-only-v1 ·
        <code>oba-szvav-native-hand-20261216-v2</code>. Profile availability is
        separate from global capability. Global status remains not implemented.
        These are educational screening examples, not commissioned controls.
      </p>
      <p>
        States require complete raw qualified evidence. Supplied-state execution
        is unsupported. Bindings, physical coil stations, SP/CSP, units, windows
        and allowances come from the exact request and source contract; this
        view does not infer them. Legacy equations/defaults are a separate
        contract.
      </p>
      <p>
        This card has {{ rule.unitarySZVAVNative?.examples.length ?? 0 }} frozen
        native witnesses, with independent full responses and authority files.
        This is a source inventory count, not a verified performance or
        capability badge. This card's
        {{ rule.unitarySZVAVNative?.legacyConditionCount ?? 0 }} legacy
        condition obligations remain open. Shared operational policy obligations
        remain separate and open; see the
        <a
          href="./vectors/_szvav-contracts/docs/evidence/szvav-additive-admission-audit-20261216/_generated/inventory.json"
          >family and shared-policy preservation inventory</a
        >.
      </p>
      <p>
        <a
          href="./vectors/_szvav-contracts/docs/unitary-native/szvav-transport.md"
          >Exact raw source contract</a
        >
        ·
        <a
          href="./vectors/_szvav-contracts/spec/unitary-native/szvav-v1/request.schema.json"
          >Request schema</a
        >
        ·
        <a
          href="./vectors/_szvav-contracts/spec/unitary-native/szvav-v1/response.schema.json"
          >Response schema</a
        >
        ·
        <a
          href="./vectors/_szvav-contracts/spec/unitary-native/szvav-v1/amendments/v3/README.md"
          >Reviewed v3 arithmetic diagnostics</a
        >
        ·
        <a :href="`./vectors/${rule.id}/native/index.json`" download
          >Card literal index</a
        >
      </p>
      <details>
        <summary>All original native examples and downloads</summary>
        <ul>
          <li
            v-for="example in rule.unitarySZVAVNative?.examples"
            :key="example.id"
          >
            {{ example.id }}:
            <a :href="example.url" download>Original raw request</a> ·
            <a :href="example.expectedUrl" download
              >Independent complete response</a
            >
            ·
            <a :href="example.authorityUrl" download>Source authority</a>
          </li>
        </ul>
      </details>
      <details>
        <summary>
          Recursive schemas, diagnostic policies and authority pins
        </summary>
        <ul>
          <li
            v-for="contract in rule.unitarySZVAVNative?.contracts"
            :key="contract.path"
          >
            <a :href="contract.url" download>{{ contract.path }}</a>
          </li>
        </ul>
      </details>
      <UnitarySZVAVRunner :key="rule.id" :rule="rule" />
    </template>
  </section>
</template>
