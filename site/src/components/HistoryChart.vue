<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'

import { toClock, toSeconds } from '@/lib/format'

const props = defineProps({
  years: { type: Array, required: true },
  records: { type: Array, required: true },
  latestYear: { type: Number, required: true },
  label: { type: String, required: true },
})

const HEIGHT = 260
const MARGIN = { top: 12, right: 12, bottom: 28, left: 44 }

const frame = ref(null)
const width = ref(600)
const activeYear = ref(null)

let observer
onMounted(() => {
  observer = new ResizeObserver(([entry]) => (width.value = entry.contentRect.width))
  observer.observe(frame.value)
})
onBeforeUnmount(() => observer.disconnect())

const yearOf = (result) => Number(result.Date.slice(0, 4))

const points = computed(() =>
  props.years.map((result) => ({
    year: yearOf(result),
    seconds: toSeconds(result.Time),
    result,
  })),
)

const firstYear = computed(() => points.value[0].year)

const yTicks = computed(() => {
  const seconds = points.value.map((p) => p.seconds)
  const [low, high] = [Math.min(...seconds), Math.max(...seconds)]
  const step = [60, 120, 300, 600].find((s) => (high - low) / s <= 5)
  const ticks = []
  for (let t = Math.floor(low / step) * step; t < high + step; t += step) ticks.push(t)
  return ticks
})

const xTicks = computed(() => {
  const span = props.latestYear - firstYear.value
  const room = Math.max(2, Math.floor(width.value / 70))
  const step = [1, 2, 5, 10, 20].find((s) => span / s <= room)
  const ticks = []
  for (let y = Math.ceil(firstYear.value / step) * step; y <= props.latestYear; y += step) {
    ticks.push(y)
  }
  return ticks
})

const x = (year) => {
  const span = Math.max(1, props.latestYear - firstYear.value)
  const inner = width.value - MARGIN.left - MARGIN.right - 16
  return MARGIN.left + 8 + ((year - firstYear.value) / span) * inner
}

const y = (seconds) => {
  const [low, high] = [yTicks.value[0], yTicks.value.at(-1)]
  const inner = HEIGHT - MARGIN.top - MARGIN.bottom
  return MARGIN.top + ((high - seconds) / (high - low)) * inner
}

const yearlyPath = computed(() =>
  points.value
    .map((p, i) => {
      const joined = i > 0 && points.value[i - 1].year === p.year - 1
      return `${joined ? 'L' : 'M'}${x(p.year)},${y(p.seconds)}`
    })
    .join(''),
)

const recordSteps = computed(() => {
  const best = new Map()
  for (const record of props.records) best.set(yearOf(record), record)
  return [...best].map(([year, result]) => ({ year, seconds: toSeconds(result.Time), result }))
})

const recordPath = computed(
  () =>
    recordSteps.value
      .map((p, i) => (i ? `H${x(p.year)}V${y(p.seconds)}` : `M${x(p.year)},${y(p.seconds)}`))
      .join('') + `H${x(props.latestYear)}`,
)

const active = computed(() => {
  if (activeYear.value === null) return null
  return {
    year: activeYear.value,
    fastest: points.value.find((p) => p.year === activeYear.value)?.result,
    record: recordSteps.value.findLast((p) => p.year <= activeYear.value).result,
    left: x(activeYear.value),
  }
})

const pointAt = (event) => {
  const position = event.clientX - frame.value.getBoundingClientRect().left
  const span = props.latestYear - firstYear.value
  const [start, end] = [x(firstYear.value), x(props.latestYear)]
  const year = Math.round(firstYear.value + ((position - start) / (end - start)) * span)
  activeYear.value = Math.min(props.latestYear, Math.max(firstYear.value, year))
}

const move = (event, by) => {
  event.preventDefault()
  const from = activeYear.value ?? props.latestYear + (by > 0 ? -1 : 1)
  activeYear.value = Math.min(props.latestYear, Math.max(firstYear.value, from + by))
}
</script>

<template>
  <figure>
    <ul class="legend">
      <li><span class="key yearly"></span>Fastest listed that year</li>
      <li><span class="key record"></span>Record at the time</li>
    </ul>
    <div
      ref="frame"
      class="frame"
      tabindex="0"
      role="group"
      :aria-label="`${label}. Use the left and right arrow keys to read each year; the tables below hold the same values.`"
      @pointermove="pointAt"
      @pointerdown="pointAt"
      @pointerleave="activeYear = null"
      @blur="activeYear = null"
      @keydown.left="move($event, -1)"
      @keydown.right="move($event, 1)"
    >
      <svg :width="width" :height="HEIGHT" aria-hidden="true">
        <g v-for="tick in yTicks" :key="tick">
          <line
            class="grid"
            :x1="MARGIN.left"
            :x2="width - MARGIN.right"
            :y1="y(tick)"
            :y2="y(tick)"
          />
          <text :x="MARGIN.left - 8" :y="y(tick) + 4" text-anchor="end">{{ toClock(tick) }}</text>
        </g>
        <text v-for="tick in xTicks" :key="tick" :x="x(tick)" :y="HEIGHT - 8" text-anchor="middle">
          {{ tick }}
        </text>
        <line
          v-if="active"
          class="crosshair"
          :x1="active.left"
          :x2="active.left"
          :y1="MARGIN.top"
          :y2="HEIGHT - MARGIN.bottom"
        />
        <path class="record" :d="recordPath" />
        <path class="yearly" :d="yearlyPath" />
        <circle
          v-for="p in points"
          :key="p.year"
          :cx="x(p.year)"
          :cy="y(p.seconds)"
          :r="p.year === activeYear ? 6 : 4"
        />
      </svg>
      <div
        v-if="active"
        class="tooltip"
        aria-live="polite"
        :class="{ flip: active.left > width / 2 }"
        :style="{ left: `${active.left}px` }"
      >
        <span>{{ active.year }}</span>
        <p v-if="active.fastest">
          <strong>{{ active.fastest.Time }}</strong> {{ active.fastest.Name }}
        </p>
        <p v-else>No listed result</p>
        <p v-if="active.record.Date !== active.fastest?.Date" class="muted">
          Record {{ active.record.Time }}, {{ active.record.Name }}
        </p>
      </div>
    </div>
  </figure>
</template>

<style scoped>
figure {
  margin: 0;
}

.legend {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem 1.25rem;
  padding: 0;
  list-style: none;
  font-size: 0.9rem;
}

.key {
  display: inline-block;
  width: 18px;
  height: 2px;
  margin-right: 0.4rem;
  vertical-align: middle;
}

.key.yearly {
  background: var(--series-yearly);
}

.key.record {
  background: var(--series-record);
}

.frame {
  position: relative;
  height: 260px;
  touch-action: pan-y;
}

svg {
  position: absolute;
  inset: 0;
  overflow: visible;
}

text {
  fill: var(--color-muted);
  font-size: 12px;
  font-variant-numeric: tabular-nums;
}

.grid {
  stroke: var(--color-border);
}

.crosshair {
  stroke: var(--color-border-hover);
}

path {
  fill: none;
  stroke-width: 2;
  stroke-linejoin: round;
  stroke-linecap: round;
}

path.yearly {
  stroke: var(--series-yearly);
}

path.record {
  stroke: var(--series-record);
}

circle {
  fill: var(--series-yearly);
  stroke: var(--color-background);
  stroke-width: 2;
}

.tooltip {
  position: absolute;
  top: 0;
  z-index: 1;
  width: max-content;
  max-width: 48%;
  margin-left: 10px;
  padding: 0.5rem 0.7rem;
  border: 1px solid var(--color-border-hover);
  border-radius: 6px;
  background: var(--color-background);
  font-size: 0.85rem;
  pointer-events: none;
}

.tooltip.flip {
  margin-left: -10px;
  transform: translateX(-100%);
}

.muted {
  color: var(--color-muted);
}
</style>
