const countryNames = new Intl.DisplayNames(['en'], { type: 'region' })
const longDate = new Intl.DateTimeFormat('en-GB', {
  day: 'numeric',
  month: 'long',
  year: 'numeric',
  timeZone: 'UTC',
})

export const countryName = (code) => (code ? countryNames.of(code.toUpperCase()) : '')

export const formatDate = (iso) => longDate.format(new Date(iso))

export const toSeconds = (time) => {
  const [hours, minutes, seconds] = time.split(':').map(Number)
  return hours * 3600 + minutes * 60 + seconds
}

export const toClock = (seconds) =>
  `${Math.floor(seconds / 3600)}:${String(Math.floor((seconds % 3600) / 60)).padStart(2, '0')}`

export const ordinal = (n) => {
  const suffix = { one: 'st', two: 'nd', few: 'rd', other: 'th' }
  return `${n}${suffix[new Intl.PluralRules('en', { type: 'ordinal' }).select(n)]}`
}

const plural = (n, unit) => `${n} ${unit}${n === 1 ? '' : 's'}`

export const formatDuration = (fromIso, toIso) => {
  const from = new Date(fromIso)
  const to = new Date(toIso)
  let months = (to.getUTCFullYear() - from.getUTCFullYear()) * 12
  months += to.getUTCMonth() - from.getUTCMonth()
  if (to.getUTCDate() < from.getUTCDate()) months -= 1
  if (months < 1) return plural(Math.round((to - from) / 86400000), 'day')
  if (months < 12) return plural(months, 'month')
  const rest = months % 12
  return plural(Math.floor(months / 12), 'year') + (rest ? ` ${plural(rest, 'month')}` : '')
}

export const normalize = (text) =>
  text
    .normalize('NFD')
    .replace(/\p{Diacritic}/gu, '')
    .replace(/ł/g, 'l')
    .replace(/Ł/g, 'L')
    .replace(/ø/gi, 'o')
    .toLowerCase()
