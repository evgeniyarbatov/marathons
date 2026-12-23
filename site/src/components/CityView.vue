<script setup>
import { computed, onMounted, ref } from 'vue'

import AthleteName from './AthleteName.vue'
import HistoryChart from './HistoryChart.vue'
import ResultNote from './ResultNote.vue'
import { countryName, formatDate, formatDuration } from '@/lib/format'

const props = defineProps({
  city: { type: Object, required: true },
  history: { type: Object, required: true },
  links: { type: Object, required: true },
  latestYear: { type: Number, required: true },
})

const heading = ref(null)
onMounted(() => heading.value.focus({ preventScroll: true }))

const MIN_CHART_YEARS = 3

const sections = computed(() =>
  ['Men', 'Women']
    .filter((gender) => props.history[gender])
    .map((gender) => {
      const { Records: records, Years: years } = props.history[gender]
      return {
        gender,
        years,
        records: records.map((record, i) => ({
          ...record,
          held: records[i + 1] ? formatDuration(record.Date, records[i + 1].Date) : 'Still stands',
        })),
        charted: years.length >= MIN_CHART_YEARS,
      }
    }),
)

const counts = computed(() => {
  const { city } = props
  const athletes = city['People Count']
  const countries = city['Country Count']
  return [
    `${athletes} ${athletes === 1 ? 'athlete' : 'athletes'} in the dataset`,
    `(${city.Men} men, ${city.Women} women)`,
    `from ${countries} ${countries === 1 ? 'country' : 'countries'}`,
  ].join(' ')
})
</script>

<template>
  <article>
    <h2 ref="heading" tabindex="-1">
      {{ city.City }} <span :class="`fi fi-${city.Country}`" aria-hidden="true"></span>
    </h2>
    <p class="summary">{{ countryName(city.Country) }}. {{ counts }}.</p>

    <section v-for="section in sections" :key="section.gender">
      <h3>{{ section.gender }}</h3>

      <template v-if="section.charted">
        <HistoryChart
          :years="section.years"
          :records="section.records"
          :latest-year="latestYear"
          :label="`${section.gender}’s fastest listed time in ${city.City} by year`"
        />
        <h4>Who held the record</h4>
        <ul class="results">
          <li v-for="record in [...section.records].reverse()" :key="record.Date">
            <span class="time">{{ record.Time }}</span>
            <span class="who">
              <AthleteName :result="record" :links="links" />
              <span class="when">{{ formatDate(record.Date) }}</span>
              <ResultNote :result="record" />
            </span>
            <span class="held">{{ record.held }}</span>
          </li>
        </ul>
        <details>
          <summary>Fastest listed time in each of {{ section.years.length }} years</summary>
          <ul class="results">
            <li v-for="result in [...section.years].reverse()" :key="result.Date">
              <span class="time">{{ result.Time }}</span>
              <span class="who">
                <AthleteName :result="result" :links="links" />
                <span class="when">{{ formatDate(result.Date) }}</span>
              </span>
            </li>
          </ul>
        </details>
      </template>

      <ul v-else class="results">
        <li v-for="result in [...section.years].reverse()" :key="result.Date">
          <span class="time">{{ result.Time }}</span>
          <span class="who">
            <AthleteName :result="result" :links="links" />
            <span class="when">{{ formatDate(result.Date) }}</span>
            <ResultNote :result="result" />
          </span>
          <span v-if="result.Date === section.records.at(-1).Date" class="held">Record</span>
        </li>
      </ul>
    </section>

    <p class="scope">
      Records are the fastest listed result run in the city on any course, championships included.
    </p>
  </article>
</template>

<style scoped>
h2 {
  font-size: 1.75rem;
  outline: none;
}

h3 {
  margin: 2rem 0 0.5rem;
  font-size: 1.25rem;
}

h4 {
  margin: 1.25rem 0 0.25rem;
}

.summary,
.scope {
  color: var(--color-muted);
}

.scope {
  margin-top: 2rem;
}

.results {
  padding: 0;
  list-style: none;
}

.results li {
  display: grid;
  grid-template-columns: 5rem 1fr auto;
  gap: 0.75rem;
  padding: 0.5rem 0;
  border-bottom: 1px solid var(--color-border);
}

.time {
  font-weight: 600;
  color: var(--color-heading);
  font-variant-numeric: tabular-nums;
}

.when {
  display: block;
  color: var(--color-muted);
}

.held {
  text-align: right;
}

details {
  margin-top: 1rem;
}

summary {
  cursor: pointer;
  padding: 0.4rem 0;
}
</style>
