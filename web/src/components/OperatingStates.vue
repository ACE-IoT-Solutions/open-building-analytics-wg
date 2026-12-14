<script setup lang="ts">
import stateRules from "../data/generated/g36-state-rules.json";
defineProps<{ ruleId?: string }>();
// Labels summarize the published classifier; rule applicability comes from cards.
const states = [
  { id: "1", label: "Heating", condition: "H > 0, C = 0, D = L" },
  {
    id: "2",
    label: "Free cooling",
    condition: "H = 0, C = 0, D strictly between L and U",
  },
  {
    id: "3",
    label: "Mechanical cooling · full outdoor-air configuration",
    condition: "H = 0, C > 0, D = U",
  },
  {
    id: "4",
    label: "Mechanical cooling · minimum outdoor-air configuration",
    condition: "H = 0, C > 0, D = L",
  },
  {
    id: "5",
    label: "Other known operating condition",
    condition: "Complete valid evidence matches no normal state",
  },
];
</script>
<template>
  <figure class="operating-states">
    <figcaption>
      Diagnostic operating states and eligible fault conditions
    </figcaption>
    <p>
      A state describes the current commanded configuration. These are
      eligibility groups, not a required sequence or an inference from
      temperature or airflow. Fan proof, installed equipment, complete evidence
      and timing gates also apply. For checks requiring state, missing state
      evidence stays unknown; it does not become state 5. FC01–FC03 do not
      require a state input; FC04 counts changes between known states. FC05–FC15
      have explicit state eligibility gates.
    </p>
    <ol class="state-map">
      <li v-for="state in states" :key="state.id">
        <h3>State {{ state.id }} · {{ state.label }}</h3>
        <p>{{ state.condition }}</p>
        <ul>
          <li
            v-for="rule in stateRules.filter(
              (item) =>
                item.states.includes(state.id) ||
                item.states.includes('all-known'),
            )"
            :key="rule.id"
          >
            <a
              :href="`#rules/${rule.id}`"
              :aria-current="rule.id === ruleId ? 'page' : undefined"
            >
              {{ rule.id.replace("g36.mzvav.", "").toUpperCase() }}
              <span class="state-rule-title">{{ rule.title }}</span>
            </a>
          </li>
        </ul>
      </li>
    </ol>
    <p>
      H and C are heating and cooling commands. D is the bound damper command.
      Return-fan topology uses return damper L = MaxRA-P, U = 0;
      separate-minimum relief topology uses economizer outdoor damper L = 0, U =
      100; common-damper relief topology uses outdoor damper L = MinOA-P, U =
      100. Endpoints can be dynamic. Ambiguous simultaneous normal-state matches
      remain unknown.
    </p>
    <p>
      FC04 counts transitions between known states; it is not a temperature
      assessment tied to a single state. Physical absence of a coil requires
      omitting its tests; a missing coil measurement does not establish absence.
    </p>
    <p>
      Basis: public G36 addendum u and the reviewed rule cards.
      <a
        href="https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/blob/main/spec/operating-state.md"
        >Classifier contract and topology limits</a
      >.
    </p>
  </figure>
</template>
<style scoped lang="scss">
.operating-states {
  margin: 1rem 0;
}
figcaption {
  font-weight: 700;
}
.state-map {
  list-style: none;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 290px), 1fr));
  gap: 1rem;
}
.state-map > li {
  border: 1px solid var(--oba-border);
  border-radius: 0.4rem;
  padding: 1rem;
  background: var(--oba-bg-panel);
}
h3 {
  margin-top: 0;
  font-size: 1.1rem;
}
.state-map ul {
  padding-left: 1.3rem;
}
.state-map a[aria-current] {
  font-weight: 700;
}
.state-rule-title {
  display: block;
  font-size: 0.9rem;
}
</style>
