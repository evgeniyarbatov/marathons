import { reactive, watch } from 'vue'

export const SORT_KEYS = ['city', 'country', 'time', 'athlete', 'year', 'latest']

const read = () => {
  const params = new URLSearchParams(window.location.search)
  const sort = params.get('sort') ?? 'time'
  const key = sort.replace(/^-/, '')
  const known = SORT_KEYS.includes(key)
  return {
    gender: params.get('gender') === 'women' ? 'Women' : 'Men',
    query: params.get('q') ?? '',
    showAll: params.get('show') === 'all',
    sortKey: known ? key : 'time',
    descending: known && sort.startsWith('-'),
    city: params.get('city'),
  }
}

const toUrl = (state) => {
  const params = new URLSearchParams()
  if (state.city) params.set('city', state.city)
  if (state.gender === 'Women') params.set('gender', 'women')
  if (state.query) params.set('q', state.query)
  if (state.showAll) params.set('show', 'all')
  const sort = `${state.descending ? '-' : ''}${state.sortKey}`
  if (sort !== 'time') params.set('sort', sort)
  const search = params.toString()
  return `${window.location.pathname}${search ? `?${search}` : ''}`
}

export const state = reactive(read())
let shownCity = state.city
let restoring = false

watch(
  state,
  () => {
    if (restoring) return
    const url = toUrl(state)
    if (state.city === shownCity) {
      window.history.replaceState(null, '', url)
      return
    }
    shownCity = state.city
    if (url !== `${window.location.pathname}${window.location.search}`) {
      window.history.pushState(null, '', url)
    }
  },
  { flush: 'sync' },
)

window.addEventListener('popstate', () => {
  const next = read()
  shownCity = next.city
  restoring = true
  Object.assign(state, next)
  restoring = false
})

export const cityUrl = (city) => toUrl({ ...state, city })
