<script setup>
import { countryName } from '@/lib/format'

defineProps({
  result: { type: Object, required: true },
  links: { type: Object, required: true },
})
</script>

<template>
  <span
    v-if="result.Country"
    :class="`fi fi-${result.Country}`"
    role="img"
    :aria-label="countryName(result.Country)"
  ></span>
  {{ ' ' }}
  <a v-if="links[result.Name]" :href="links[result.Name]" target="_blank" rel="noopener">{{
    result.Name
  }}</a>
  <template v-else>{{ result.Name }}</template>
</template>
