<template>
  <section class="space-y-3 rounded-xl border bg-white p-3" aria-label="Ergebniskarte">
    <div class="flex flex-wrap items-center gap-3">
      <label class="font-semibold">Kartenausschnitt
        <select v-model="state" class="ml-1 rounded border p-1 font-normal">
          <option v-if="!preferences.state_code" value="">Deutschland</option>
          <option v-for="s in states" :key="s.code" :value="s.code">{{ s.name }}</option>
        </select>
      </label>
      <label><input v-model="showUniversities" type="checkbox"> Hochschulen</label>
      <label><input v-model="showAirports" type="checkbox"> Linienflughäfen</label>
    </div>
    <p v-if="stateSummary && state" class="text-sm">{{ stateSummary }}</p>
    <svg width="0" height="0" aria-hidden="true" class="absolute">
      <defs><pattern id="match-map-missing" width="7" height="7" patternUnits="userSpaceOnUse">
        <rect width="7" height="7" fill="#fffbeb"/><path d="M-1 1L1 -1 M0 7L7 0 M6 8L8 6" stroke="#92400e" stroke-width="2"/>
      </pattern></defs>
    </svg>
    <div ref="container" class="isolate h-[55vh] min-h-80 w-full rounded-lg border" />
    <p v-if="showUniversities" class="text-xs text-teal-800">Türkis · Hochschulorte (GeoNames, CC BY), nach Fach, Art und Rang gefiltert. Punkt für Details auswählen. Die Entfernung begrenzt die Wohnorte.</p>
    <UniversityList v-if="showUniversities && selectedSites.length && directory" :sites="selectedSites" :ranks="directory.ranks" />
    <p role="status" class="text-sm">{{ message }}</p>
    <div class="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs">
      <strong>{{ state ? 'Passung (Punkte)' : 'Gemeinden mit erfüllten Mindestwerten (%)' }}</strong>
      <span v-for="band in bands" :key="band.label"><i class="swatch" :style="{ background: band.color }" /> {{ band.label }}</span>
      <span v-if="state"><i class="swatch bg-slate-400" /> Minimum verfehlt</span>
      <span><i class="swatch missing" /> Daten fehlen</span>
      <span v-if="state"><i class="swatch bg-white" /> Erfüllt, Passung offen</span>
    </div>
    <div v-if="town" class="space-y-2 border-t pt-2 text-sm" aria-live="polite">
      <strong>{{ town.name }}</strong> · {{ statusLabels[town.status] }}
      <span v-if="town.score != null"> · Passung {{ town.score.toLocaleString('de-DE') }}/100</span>
      <span v-if="town.population != null"> · {{ town.population.toLocaleString('de-DE') }} Einwohner (31.12.2025)</span>
      <NuxtLink :to="'/region/' + town.slug" class="ml-2 text-sky-800 underline">Ortsprofil</NuxtLink>
      <p v-for="reason in town.reasons" :key="reason">{{ reason }}</p>
      <fieldset class="flex flex-wrap gap-3">
        <legend class="mb-1 font-medium">Einrichtungen in {{ town.name }} (OpenStreetMap)</legend>
        <label v-for="poi in amenities" :key="poi.key">
          <input v-model="enabled" :value="poi.key" type="checkbox"> {{ poi.label }}
          <span v-if="counts[poi.key] !== undefined">({{ counts[poi.key] }})</span>
        </label>
      </fieldset>
    </div>
    <p v-if="showAirports" class="text-xs text-slate-600">Linienflughäfen in Deutschland und Nachbarländern · OurAirports · Abruf 02.12.2026</p>
    <p v-if="town && enabled.length" class="text-xs text-slate-600">Die Zahlen zeigen erfasste Standorte innerhalb der Gemeindegrenze.</p>
    <p v-if="layerMessage" role="status" class="text-sm text-amber-800">{{ layerMessage }}</p>
  </section>
</template>

<script setup lang="ts">
import type { Directory, Site } from '~/utils/universities'
import type * as Leaflet from 'leaflet'
import type { FeatureCollection } from 'geojson'
import { germanStates } from '~/composables/useGermanStates'
import { buildRecommendationPayload, type FinderPreferences } from '~/composables/usePreferenceQuery'

type Status = 'matched' | 'failed' | 'unknown'
type Town = { name: string; slug: string; ars: string; status: Status; score: number | null; population: number | null; reasons: string[]; period: string | null; criteria: { label: string; value: number | null; minimum: number }[] }
type State = { name: string; state_code: string; matched: number; total: number; unknown: number; failed: number; status: Status; score: number | null }
type Airport = { name: string; iata: string; lat: number; lon: number }

const props = defineProps<{ preferences: FinderPreferences }>()
const { apiFetch } = useApi()
const { fetchAmenityPois } = useRegions()
const state = ref(props.preferences.state_code || '')
const states = computed(() => germanStates.filter(s => !props.preferences.state_code || s.code === props.preferences.state_code))
const container = ref<HTMLElement>()
const town = ref<Town | null>(null)
const message = ref('')
const stateSummary = ref('')
const layerMessage = ref('')
const showUniversities = ref(false)
const selectedSites = ref<Site[]>([])
const directory = shallowRef<Directory>()
const showAirports = ref(false)
const enabled = ref<string[]>([])
const counts = ref<Record<string, number>>({})
const bands = [
  { min: 0, label: '0–<25', color: '#dbeafe' }, { min: 25, label: '25–<50', color: '#93c5fd' },
  { min: 50, label: '50–<75', color: '#3b82f6' }, { min: 75, label: '75–100', color: '#1e40af' }
]
const amenities = [
  { key: 'childcare', label: 'Kitas', color: '#b45309' },
  { key: 'school', label: 'Schulen', color: '#7e22ce' },
  { key: 'hospital', label: 'Krankenhäuser', color: '#be123c' }
]
const statusLabels = { matched: 'Mindestwerte erfüllt', failed: 'Minimum verfehlt', unknown: 'Daten fehlen' }
let L: typeof Leaflet
let map: Leaflet.Map | undefined
let regions: Leaflet.GeoJSON | undefined
let points: Leaflet.LayerGroup | undefined
let airports: Airport[] | undefined
let request = 0
let layerRequest = 0
const amenityRequests = new Map<string, ReturnType<typeof fetchAmenityPois>>()
watch(town, () => amenityRequests.clear())

function fill(p: Town | State) {
  if (p.status === 'failed') return '#94a3b8'
  if (p.status === 'unknown') return 'url(#match-map-missing)'
  if (p.score == null) return '#ffffff'
  return bands.reduce((current, band) => p.score! >= band.min ? band.color : current, bands[0].color)
}

function label(text: string) {
  const node = document.createElement('span')
  node.textContent = text
  return node
}

async function drawRegions() {
  if (!map) return
  const ticket = ++request
  const scope = state.value
  town.value = null
  stateSummary.value = ''
  regions?.remove()
  message.value = 'Kartendaten werden geladen …'
  try {
    const data = await apiFetch<FeatureCollection>('/recommendations/map', {
      method: 'POST', body: { ...buildRecommendationPayload(props.preferences), state_code: scope || null }
    })
    if (!map || ticket !== request) return
    const style = (p: Town | State) => ({ color: '#475569', weight: 1, fillColor: fill(p), fillOpacity: 0.8 })
    regions = L.geoJSON(data, {
      style: feature => style(feature!.properties as Town | State),
      pointToLayer: (f, xy) => L.circleMarker(xy, { ...style(f.properties as Town), radius: 5 }),
      onEachFeature(f, layer) {
        const p = f.properties as State | Town
        const title = 'state_code' in p
          ? `${p.name}: ${p.matched}/${p.total} erfüllt · ${p.unknown} offen`
          : `${p.name} · ${statusLabels[p.status]}`
        layer.bindTooltip(label(title))
        layer.on('click', () => {
          if ('state_code' in p) state.value = p.state_code
          else town.value = p
        })
      }
    }).addTo(map)
    const bounds = regions.getBounds()
    if (bounds.isValid()) map.fitBounds(bounds, { padding: [6, 6], maxZoom: 12 })
    if (scope) {
      const byStatus = { matched: 0, failed: 0, unknown: 0 }
      for (const f of data.features) byStatus[(f.properties as Town).status]++
      stateSummary.value = `${byStatus.matched} von ${data.features.length} Gemeinden erfüllen die Mindestwerte · ${byStatus.failed} verfehlt · ${byStatus.unknown} offen`
    }
    const unmapped = data.features.filter(f => !f.geometry).length
    message.value = !bounds.isValid() ? 'Keine Kartengeometrien verfügbar.' : scope
      ? 'Gemeinde auswählen, um Werte und Einrichtungen zu sehen.' : 'Bundesland auswählen, um die Gemeinden zu vergleichen.'
    if (unmapped) message.value += ` ${unmapped} Gemeinden ohne Kartenposition.`
  } catch {
    if (ticket === request) message.value = 'Kartendaten konnten nicht geladen werden.'
  }
}

async function drawPoints() {
  if (!points) return
  const ticket = ++layerRequest
  points.clearLayers()
  counts.value = {}
  layerMessage.value = ''
  const selected = town.value
  const errors: string[] = []
  function marker(lat: number, lon: number, title: string, color: string) {
    L.circleMarker([lat, lon], { pane: 'markerPane', radius: 5, color: '#fff', weight: 1, fillColor: color, fillOpacity: 1 })
      .bindTooltip(label(title)).addTo(points!)
  }
  for (const a of amenities) {
    if (!selected || !enabled.value.includes(a.key)) continue
    try {
      let request = amenityRequests.get(a.key)
      if (!request) {
        request = fetchAmenityPois(selected.ars, a.key)
        amenityRequests.set(a.key, request)
      }
      const data = await request
      if (ticket !== layerRequest) return
      counts.value[a.key] = data.features.length
      for (const f of data.features) {
        const xy = f.geometry.coordinates
        if (Array.isArray(xy) && f.geometry.type === 'Point') marker(xy[1], xy[0], String(f.properties.name || a.label), a.color)
      }
    } catch {
      if (ticket !== layerRequest) return
      amenityRequests.delete(a.key)
      errors.push(a.label)
    }
  }
  selectedSites.value = []
  if (showUniversities.value) {
    try {
      directory.value ??= await apiFetch<Directory>('/universities')
      if (ticket !== layerRequest) return
      const groups = new Map<string, Site[]>()
      const p = props.preferences
      for (const s of directory.value.sites) {
        if (p.university_field && !s.fields.includes(p.university_field)) continue
        if (p.university_kind && p.university_kind !== s.kind) continue
        if (p.university_top && (!s.dfg || directory.value.ranks[s.dfg][0].rank > p.university_top)) continue
        const key = s.lat + ',' + s.lon
        if (!groups.has(key)) groups.set(key, [])
        groups.get(key)!.push(s)
      }
      for (const group of groups.values()) {
        const s = group[0]
        L.circleMarker([s.lat, s.lon], { pane: 'markerPane', radius: 6, color: '#fff', weight: 1, fillColor: '#00796b', fillOpacity: 1, bubblingMouseEvents: false })
          .bindTooltip(label(s.town + ' · ' + group.length + ' Hochschulmeldungen'))
          .on('click', () => { selectedSites.value = group }).addTo(points!)
      }
    } catch { errors.push('Hochschulen') }
  }
  if (showAirports.value) {
    try {
      airports ??= await $fetch<Airport[]>('/scheduled-airports.json')
      if (ticket === layerRequest) for (const a of airports) marker(a.lat, a.lon, `Linienflughafen · ${a.name} ${a.iata}`, '#0f172a')
    } catch { errors.push('Linienflughäfen') }
  }
  if (ticket === layerRequest && errors.length) layerMessage.value = 'Laden fehlgeschlagen: ' + errors.join(', ')
}

watch(() => props.preferences.state_code, code => { state.value = code || '' })
watch([state, () => props.preferences], drawRegions)
watch([town, enabled, showAirports, showUniversities, () => props.preferences], drawPoints, { deep: true })
onMounted(async () => {
  L = await import('leaflet')
  if (!container.value) return
  map = L.map(container.value).setView([51.2, 10.4], 6)
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '&copy; OpenStreetMap contributors' }).addTo(map)
  points = L.layerGroup().addTo(map)
  await Promise.all([drawRegions(), drawPoints()])
})
onBeforeUnmount(() => {
  request++
  layerRequest++
  map?.remove()
  map = undefined
})
</script>

<style scoped>
.swatch { display: inline-block; width: 1em; height: 1em; vertical-align: middle; border: 1px solid #64748b; }
.missing { background: repeating-linear-gradient(135deg,#fffbeb 0 3px,#92400e 3px 4px); }
</style>
