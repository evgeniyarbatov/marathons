<script setup>
import { computed } from 'vue'

import AthleteName from './AthleteName.vue'
import ResultNote from './ResultNote.vue'
import { countryName, normalize, ordinal, toSeconds } from '@/lib/format'
import { cityUrl, state } from '@/lib/viewState'

const props = defineProps({
  cities: { type: Array, required: true },
  bestTimes: { type: Array, required: true },
  latestTimes: { type: Array, required: true },
  links: { type: Object, required: true },
  latestYear: { type: Number, required: true },
})

const COLUMNS = [
  { key: 'city', label: 'City' },
  { key: 'country', label: 'Country' },
  { key: 'time', label: 'Best time' },
  { key: 'athlete', label: 'Athlete' },
  { key: 'year', label: 'Year' },
  { key: 'latest', label: 'Latest winner' },
]

const SORT_VALUES = {
  city: (row) => row.city,
  country: (row) => row.country,
  time: (row) => toSeconds(row.best.Time),
  athlete: (row) => row.best.Name,
  year: (row) => row.best.Date,
  latest: (row) => row.latest.Date,
}

const rows = computed(() => {
  const cities = new Map(props.cities.map((city) => [city.City, city]))
  const latest = new Map(
    props.latestTimes.filter((r) => r.Gender === state.gender).map((r) => [r.City, r]),
  )
  return props.bestTimes
    .filter((r) => r.Gender === state.gender)
    .map((best) => {
      const city = cities.get(best.City)
      const last = latest.get(best.City)
      const country = countryName(city.Country)
      return {
        city: best.City,
        code: city.Country,
        country,
        best,
        latest: last,
        recordIsLatest: last.Date === best.Date && last.Name === best.Name,
        haystack: normalize(
          [best.City, ...city['Other Names'], country, best.Name, last.Name].join(' '),
        ),
      }
    })
})

const visibleRows = computed(() => {
  const words = normalize(state.query).split(/\s+/).filter(Boolean)
  const value = SORT_VALUES[state.sortKey]
  const direction = state.descending ? -1 : 1
  return rows.value
    .filter((row) =>
      words.length
        ? words.every((word) => row.haystack.includes(word))
        : state.showAll || row.latest.Year === props.latestYear,
    )
    .sort((a, b) => {
      const [x, y] = [value(a), value(b)]
      const order = typeof x === 'number' ? x - y : x.localeCompare(y)
      return order * direction || a.city.localeCompare(b.city)
    })
})

const status = computed(() => {
  const shown = visibleRows.value.length
  const total = rows.value.length
  const who = state.gender.toLowerCase()
  if (state.query.trim()) return `${shown} of ${total} cities match, in any year`
  if (state.showAll) return `All ${total} cities with a listed ${who}’s result`
  return `${shown} of ${total} cities have a listed ${who}’s result in ${props.latestYear}`
})

const sortBy = (key) => {
  state.descending = state.sortKey === key ? !state.descending : false
  state.sortKey = key
}

const ariaSort = (key) => {
  if (state.sortKey !== key) return undefined
  return state.descending ? 'descending' : 'ascending'
}

const openCity = (event, city) => {
  if (event.metaKey || event.ctrlKey || event.shiftKey) return
  event.preventDefault()
  state.city = city
}
</script>

<template>
  <section aria-label="Marathon cities">
    <form class="controls" role="search" @submit.prevent>
      <fieldset class="switch">
        <legend class="sr-only">Results for</legend>
        <label v-for="gender in ['Men', 'Women']" :key="gender">
          <input v-model="state.gender" type="radio" name="gender" :value="gender" />
          <span>{{ gender }}</span>
        </label>
      </fieldset>
      <input
        v-model="state.query"
        class="search"
        type="search"
        placeholder="City, country or athlete"
        aria-label="Search by city, country or athlete"
      />
      <label class="check">
        <input v-model="state.showAll" type="checkbox" />
        Show all years
      </label>
      <label class="phone-sort">
        Sort by
        <select :value="state.sortKey" @change="sortBy($event.target.value)">
          <option v-for="column in COLUMNS" :key="column.key" :value="column.key">
            {{ column.label }}
          </option>
        </select>
        <button type="button" @click="state.descending = !state.descending">
          {{ state.descending ? 'Descending' : 'Ascending' }}
        </button>
      </label>
    </form>
    <p class="status" role="status">{{ status }}</p>

    <table v-if="visibleRows.length">
      <thead>
        <tr>
          <th
            v-for="column in COLUMNS"
            :key="column.key"
            scope="col"
            :aria-sort="ariaSort(column.key)"
          >
            <button type="button" @click="sortBy(column.key)">
              {{ column.label }}
              <span class="arrow" aria-hidden="true">{{
                state.sortKey === column.key ? (state.descending ? '↓' : '↑') : ''
              }}</span>
            </button>
          </th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in visibleRows" :key="row.city">
          <th scope="row" class="city">
            <a :href="cityUrl(row.city)" @click="openCity($event, row.city)">{{ row.city }}</a>
          </th>
          <td class="country">
            <span :class="`fi fi-${row.code}`" aria-hidden="true"></span> {{ row.country }}
          </td>
          <td class="time">{{ row.best.Time }}</td>
          <td class="athlete">
            <AthleteName :result="row.best" :links="links" />
            <ResultNote :result="row.best" />
          </td>
          <td class="year">{{ row.best.Year }}</td>
          <td class="latest">
            <span v-if="row.recordIsLatest" class="marker">Record is the latest result</span>
            <template v-else>
              <span class="latest-label">Latest: </span>
              <AthleteName :result="row.latest" :links="links" />
              {{ ' ' }}
              <span class="detail">
                {{ row.latest.Time }}, {{ row.latest.Year
                }}<template v-if="row.latest.Place"> ({{ ordinal(row.latest.Place) }})</template>
              </span>
            </template>
          </td>
        </tr>
      </tbody>
    </table>
    <p v-else class="empty">No city, country or athlete matches “{{ state.query }}”.</p>
  </section>
</template>

<style scoped>
.controls {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem 1rem;
}

.switch {
  display: flex;
  border: 1px solid var(--color-border-hover);
  border-radius: 6px;
  padding: 0;
  overflow: hidden;
}

.switch input {
  position: absolute;
  opacity: 0;
}

.switch span {
  display: block;
  padding: 0.45rem 1rem;
  cursor: pointer;
}

.switch input:checked + span {
  background: var(--color-heading);
  color: var(--color-background);
}

.switch input:focus-visible + span {
  outline: 2px solid var(--color-link);
  outline-offset: -4px;
}

.search {
  flex: 1 1 16rem;
  min-width: 0;
}

.check {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  min-height: 2.5rem;
}

.phone-sort {
  display: none;
}

.status {
  margin: 0.75rem 0;
  color: var(--color-muted);
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead th {
  position: sticky;
  top: 0;
  z-index: 1;
  background: var(--color-background);
  box-shadow: inset 0 -1px 0 var(--color-border-hover);
  text-align: left;
  white-space: nowrap;
}

thead button {
  border: 0;
  background: none;
  padding: 0.6rem 0;
  font-weight: 600;
}

.arrow {
  display: inline-block;
  width: 1em;
}

td,
tbody th {
  padding: 0.55rem 1rem 0.55rem 0;
  border-bottom: 1px solid var(--color-border);
  text-align: left;
  vertical-align: top;
}

.city a {
  font-weight: 600;
}

.time,
.year {
  font-variant-numeric: tabular-nums;
}

.time {
  font-weight: 600;
  color: var(--color-heading);
}

.detail {
  display: block;
  color: var(--color-muted);
  font-variant-numeric: tabular-nums;
}

.latest-label {
  display: none;
}

.marker {
  color: var(--color-muted);
}

.empty {
  padding: 2rem 0;
}

@media (max-width: 760px) {
  thead {
    display: none;
  }

  table,
  tbody {
    display: block;
  }

  tr {
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 0.15rem 0.75rem;
    padding: 0.75rem 0;
    border-bottom: 1px solid var(--color-border);
  }

  td,
  tbody th {
    padding: 0;
    border: 0;
    min-width: 0;
    overflow-wrap: anywhere;
  }

  .city {
    grid-area: 1 / 1;
    font-size: 1.1rem;
  }

  .time {
    grid-area: 1 / 2;
    font-size: 1.1rem;
    text-align: right;
  }

  .athlete {
    grid-area: 2 / 1;
  }

  .year {
    grid-area: 2 / 2;
    text-align: right;
  }

  .country {
    grid-area: 3 / 1 / auto / span 2;
    color: var(--color-muted);
  }

  .latest {
    grid-area: 4 / 1 / auto / span 2;
    color: var(--color-muted);
  }

  .latest-label,
  .detail {
    display: inline;
  }

  .phone-sort {
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }
}
</style>
