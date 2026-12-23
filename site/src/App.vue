<script setup>
import { computed, nextTick, onMounted, ref, shallowRef, watch } from 'vue'

import CityTable from './components/CityTable.vue'
import CityView from './components/CityView.vue'
import { cityUrl, state } from './lib/viewState'

const data = shallowRef(null)
const history = shallowRef(null)
const failed = ref(false)
let tableScroll = 0

const load = async (name) => {
  const response = await fetch(`${import.meta.env.BASE_URL}${name}.json`)
  if (!response.ok) throw new Error(`${name}.json: ${response.status}`)
  return response.json()
}

const attempt = async (task) => {
  try {
    await task()
  } catch (error) {
    failed.value = true
    console.error('Failed to load marathon data:', error)
  }
}

onMounted(() =>
  attempt(async () => {
    const [cities, bestTimes, latestTimes, links, coverage] = await Promise.all(
      ['marathons', 'best_times', 'latest_times', 'links', 'coverage'].map(load),
    )
    const latestYear = Number(coverage['Latest Date'].slice(0, 4))
    data.value = { cities, bestTimes, latestTimes, links, latestYear }
  }),
)

const city = computed(() => data.value?.cities.find((c) => c.City === state.city))

watch(
  () => state.city,
  async (name, previous) => {
    if (name && !previous) tableScroll = window.scrollY
    document.title = name ? `${name} · Marathon Records` : 'Marathon Records'
    if (name && !history.value) {
      attempt(async () => {
        history.value = await load('history')
      })
    }
    await nextTick()
    if (previous !== undefined) window.scrollTo(0, name ? 0 : tableScroll)
  },
  { immediate: true },
)

const close = (event) => {
  event.preventDefault()
  state.city = null
}
</script>

<template>
  <p v-if="failed" role="alert">The marathon data did not load. Reload the page to try again.</p>
  <p v-else-if="!data || (city && !history)" role="status">Loading results…</p>
  <template v-else-if="state.city">
    <p class="back"><a :href="cityUrl(null)" @click="close">← All cities</a></p>
    <CityView
      v-if="city"
      :city="city"
      :history="history[city.City]"
      :links="data.links"
      :latest-year="data.latestYear"
    />
    <p v-else>There is no city called “{{ state.city }}” in the dataset.</p>
  </template>
  <CityTable v-else v-bind="data" />
</template>

<style scoped>
.back {
  margin-bottom: 1rem;
}
</style>
