<script setup lang="ts">
defineProps<{
  roles: { name: string; unit: string }[];
  modelValue: string;
}>();
const emit = defineEmits<{ "update:modelValue": [value: string] }>();
</script>

<template>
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
      <tr v-for="role in roles" :key="role.name">
        <th>
          <button
            type="button"
            :aria-pressed="modelValue === role.name"
            @click="
              emit(
                'update:modelValue',
                modelValue === role.name ? '' : role.name,
              )
            "
          >
            {{ role.name }}
          </button>
        </th>
        <td>{{ role.unit }}</td>
      </tr>
    </tbody>
  </table>
</template>

<style scoped lang="scss">
button {
  overflow-wrap: anywhere;
  text-align: left;
}
</style>
