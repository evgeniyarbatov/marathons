<script setup>
defineProps({ result: { type: Object, required: true } })
</script>

<template>
  <details v-if="result.Note" class="note">
    <summary>Note</summary>
    <p>
      {{ result.Note }}
      <a :href="result['Note Source']" target="_blank" rel="noopener">Source</a>
    </p>
  </details>
</template>

<style scoped>
.note {
  font-size: 0.85rem;
  max-width: 34ch;
}

.note summary {
  cursor: pointer;
  color: var(--color-muted);
}
</style>
