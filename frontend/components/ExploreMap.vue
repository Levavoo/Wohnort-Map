<template>
  <div class="atlas-map">
    <div ref="container" class="canvas" aria-label="Interaktive Deutschlandkarte" />
    <button
      class="fit"
      title="Kartenausschnitt zurücksetzen"
      aria-label="Kartenausschnitt zurücksetzen"
      @click="fit"
    >
      <DeskIcon name="fit" />
    </button>
    <div class="map-note" v-if="message || layerMessage" role="status">{{ message }} {{ layerMessage }}</div>
    <div v-if="floodDepth" class="legend flood-legend">
      <b>Überflutungstiefe · HQ100</b>
      <small>Baden-Württemberg · modelliertes Flusshochwasser mit 1 % jährlicher Überschreitungswahrscheinlichkeit.</small>
      <small v-if="floodStatus" role="status">{{ floodStatus }}</small>
      <button v-if="floodNeedsZoom" class="link" @click="zoomToFlood">{{floodCenterInBounds ? 'Näher heranzoomen' : 'Beispiel am Neckar zeigen'}}</button>
      <details><summary>Tiefenklassen und Quelle</summary>
        <img :src="floodLegendUrl" alt="Amtliche Tiefenklassen von 0 bis über 4 Meter" />
        <small>Ungefärbte Flächen können außerhalb der Kartierung liegen. Für Starkregen gilt eine eigene Gefahrenkarte.</small>
        <a href="https://www.hochwasser.baden-wuerttemberg.de/hochwassergefahrenkarten" target="_blank" rel="noopener">Amtliche Hochwassergefahrenkarten ↗</a>
      </details>
    </div>
    <div v-else class="legend">
      <b>{{
        nationalScore ? 'Anteil passender Gemeinden (%)' : metrics[metric][0] + ' ' + metrics[metric][1]
      }}</b>
      <small>{{
        nationalScore
          ? 'Anteil unter Gemeinden mit prüfbaren Grenzen'
          : metrics[metric][2] +
            (!states.length ? (metric === 'score' ? ' · Median der Treffer' : ' · Median je Gemeinde im Land') : '')
      }}</small>
      <small v-if="metric === 'score' && !nationalScore"
        >Skala nach Verteilung der Treffer · Weiß ohne Wert</small
      >
      <div class="scale">
        <span v-for="(c, i) in colors" :key="c"><i :style="{ background: c }" />{{ labels[i] }}</span>
      </div>
      <small v-if="states.length && metric === 'score'"
        >Grün · passend &nbsp; / &nbsp; Grau · verfehlt &nbsp; / &nbsp; Schraffur · Daten offen</small
      >
      <small v-else-if="metric !== 'score'"
        >Weiß · keine Angabe <template v-if="states.length"> · gedimmt bei verfehlten Grenzen</template></small
      >
    </div>
    <svg width="0" height="0" style="position: absolute" aria-hidden="true">
      <defs>
        <pattern id="unknown-area" width="6" height="6" patternUnits="userSpaceOnUse">
          <rect width="6" height="6" fill="#f5f5f4" />
          <path d="M0 6L6 0" stroke="#adb3b7" />
        </pattern>
      </defs>
    </svg>
  </div>
</template>
<script setup lang="ts">
import type * as Leaflet from 'leaflet'
import type { FeatureCollection } from 'geojson'
import { germanStates } from '~/composables/useGermanStates'
import { DEFAULT_FINDER_PREFERENCES, type FinderPreferences } from '~/composables/usePreferenceQuery'
import {
  metrics,
  fmt,
  display,
  value,
  matchColors,
  palette,
  trendColors,
  statusText,
  type MapMetric,
  type Town,
} from '~/utils/explore'
import type { Directory, Site } from '~/utils/universities'
const props = defineProps<{
  states: string[]
  share: boolean
  metric: MapMetric
  town: Town | null
  rows: Map<string, Town>
  summary: Map<string, { amount: number | null; count: number; total: number; known: number }>
  preferences: FinderPreferences
  enabled: string[]
  showUniversities: boolean
  floodDepth: boolean
  showAirports: boolean
}>()
const emit = defineEmits<{
  state: [string]
  pick: [string]
  sites: [Site[]]
  counts: [Record<string, number>]
}>()
const { apiFetch } = useApi()
const { fetchAmenityPois } = useRegions()
const container = ref<HTMLElement>(),
  message = ref(''),
  layerMessage = ref('')
const town = computed(() => props.town),
  enabled = computed(() => props.enabled),
  showAirports = computed(() => props.showAirports),
  showUniversities = computed(() => props.showUniversities)
const directory = shallowRef<Directory>(),
  counts = ref<Record<string, number>>({})
watch(counts, (v) => emit('counts', v), { deep: true })
const amenities = [
  { key: 'childcare', label: 'Kitas', color: '#995811' },
  { key: 'school', label: 'Schulen', color: '#644b94' },
  { key: 'hospital', label: 'Kliniken', color: '#ac3e47' },
]
type Airport = { name: string; iata: string; lat: number; lon: number }
let L: typeof Leaflet,
  map: Leaflet.Map | undefined,
  regions: Leaflet.GeoJSON | undefined,
  points: Leaflet.LayerGroup | undefined,
  airports: Airport[] | undefined,
  request = 0,
  layerRequest = 0,
  observer: ResizeObserver
const amenityRequests = new Map<string, ReturnType<typeof fetchAmenityPois>>()
const nationalScore = computed(() => !props.states.length && props.metric === 'score' && props.share)
const trend = computed(() => ['trend', 'landTrend'].includes(props.metric))
const colors = computed(() => (trend.value ? trendColors : props.metric === 'score' ? matchColors : palette))
const cuts = computed<readonly number[]>(() => {
  if (nationalScore.value) return [20, 40, 60, 80]
  if (props.metric !== 'score') return metrics[props.metric][3]
  const values = (
    props.states.length
      ? [...props.rows.values()].filter((t) => t.status === 'matched' && props.states.includes(t.ars.slice(0,2))).map((t) => t.score)
      : [...props.summary.values()].map((s) => s.amount)
  )
    .filter((x): x is number => x != null)
    .sort((a, b) => a - b)
  const breaks = [1, 2, 3, 4].map((i) => Math.round(values[Math.floor((i * values.length) / 5)] * 10) / 10)
  return values.length >= 5 && new Set(breaks).size === 4 ? breaks : [20, 40, 60, 80]
})
const labels = computed(() =>
  trend.value
    ? ['fallend', 'offen', 'steigend']
    : ['< ' + fmt(cuts.value[0]), ...cuts.value.map((v) => '≥ ' + fmt(v))],
)
let labelsGroup: Leaflet.LayerGroup | undefined
const layers = new Map<string, Leaflet.Path>()
function label(text: string) {
  const node = document.createElement('span')
  node.textContent = text
  return node
}
function townLabels() {
  if (!map || !props.states.length || !labelsGroup) return
  labelsGroup.clearLayers()
  const occupied: { x: number; y: number }[] = []
  const candidates = [...props.rows.values()].filter(
    (t) =>
      props.states.includes(t.ars.slice(0,2)) &&
      t.lat != null &&
      t.lon != null &&
      map!.getBounds().contains([t.lat, t.lon]),
  )
  candidates.sort(
    (a, b) =>
      Number(b.ars === props.town?.ars) - Number(a.ars === props.town?.ars) || (b.pop || 0) - (a.pop || 0),
  )
  for (const t of candidates) {
    const xy: LPoint = [t.lat!, t.lon!]
    const point = map.latLngToContainerPoint(xy)
    if (occupied.some((p) => Math.abs(p.x - point.x) < 112 && Math.abs(p.y - point.y) < 29)) continue
    occupied.push(point)
    L.marker(xy, {
      interactive: false,
      keyboard: false,
      icon: L.divIcon({ className: 'state-label', html: label(t.name), iconSize: [120, 18] }),
    }).addTo(labelsGroup)
    if (occupied.length >= 65) break
  }
}
type LPoint = [number, number]
function paint() {
  townLabels()
  for (const [key, layer] of layers) {
    const t = props.rows.get(key),
      s = props.summary.get(key),
      k = props.metric
    const n = t ? value(t, k) : (s?.amount ?? null)
    const selected = props.town?.ars === key
    let color =
      n == null
        ? '#fff'
        : colors.value[trend.value ? Math.sign(n) + 1 : cuts.value.filter((c) => n >= c).length]
    if (t && k === 'score' && t.status === 'matched' && n == null) color = matchColors[3]
    if (t && k === 'score' && t.status !== 'matched')
      color = t.status === 'failed' ? '#c4c7ca' : 'url(#unknown-area)'
    layer.setStyle({
      color: selected ? '#081e36' : t ? '#65727a' : '#40555f',
      weight: selected ? 3 : t ? 0.55 : 1.05,
      fillColor: color,
      fillOpacity: props.floodDepth ? 0.06 : t?.status === 'failed' && k !== 'score' ? 0.24 : 0.84,
    })
    if (selected) layer.bringToFront()
    const name = germanStates.find((s) => s.code === key)?.name
    const title = t
      ? t.name + ' · ' + display(t[k], metrics[k][1]) + ' · ' + statusText[t.status]
      : (name || key) +
        ' · ' +
        (s ? fmt(s.count) + ' passend · ' + fmt(s.total - s.known) + ' offen' : '…') +
        (nationalScore.value
          ? ' · ' + fmt(n) + ' %'
          : ' · ' +
            (trend.value && n != null ? labels.value[Math.sign(n) + 1] : fmt(n) + ' ' + metrics[k][1]))
    if (layer.getTooltip()) layer.setTooltipContent(label(title))
    else layer.bindTooltip(label(title), { sticky: true })
  }
}
function fit() {
  const bounds = regions?.getBounds()
  if (map && container.value?.clientWidth && bounds?.isValid())
    map.fitBounds(bounds, { padding: [24, 26], maxZoom: 11, animate: false })
}
function focus() {
  const t = props.town
  if (!map || !t || !container.value?.clientWidth) return
  const layer = layers.get(t.ars) as Leaflet.Polygon | undefined
  if (layer?.getBounds) map.fitBounds(layer.getBounds(), { maxZoom: 12, padding: [55, 55] })
  else if (t.lat != null && t.lon != null) map.setView([t.lat, t.lon], 11)
}
defineExpose({ fit, focus })
async function draw() {
  if (!map) return
  const id = ++request,
    codes = props.states
  message.value = 'Grenzen werden geladen …'
  regions?.remove()
  labelsGroup?.clearLayers()
  layers.clear()
  try {
    const data:FeatureCollection = codes.length ? {type:'FeatureCollection',features:[]} : await apiFetch<FeatureCollection>('/regions/state-boundaries')
    for(let i=0;i<codes.length;i+=3){
      const parts=await Promise.all(codes.slice(i,i+3).map(code=>apiFetch<FeatureCollection>('/recommendations/map',{
        method:'POST',body:{...DEFAULT_FINDER_PREFERENCES,state_code:code}
      })))
      if(!map || id!==request)return
      for(const part of parts)data.features.push(...part.features)
    }
    if (!map || id !== request) return
    regions = L.geoJSON(data, {
      pointToLayer: (_, xy) => L.circleMarker(xy, { radius: 4 }),
      onEachFeature(f, l) {
        const key = codes.length ? f.properties.ars : f.properties.state_code
        layers.set(key, l as Leaflet.Path)
        l.on('click', () => (codes.length ? emit('pick', key) : emit('state', key)))
      },
    }).addTo(map)
    if (!codes.length) {
      const centers: Record<string, [number, number, string]> = {
        '01': [54.25, 9.65, 'Schleswig-Holstein'],
        '02': [53.56, 10, 'HH'],
        '03': [52.7, 9.45, 'Niedersachsen'],
        '04': [53.1, 8.8, 'HB'],
        '05': [51.45, 7.6, 'NRW'],
        '06': [50.6, 9, 'Hessen'],
        '07': [49.98, 7.35, 'Rheinland-Pfalz'],
        '08': [48.6, 9, 'Baden-Württemberg'],
        '09': [48.95, 11.65, 'Bayern'],
        '10': [49.4, 6.95, 'SL'],
        '11': [52.52, 13.4, 'Berlin'],
        '12': [52.06, 13.6, 'Brandenburg'],
        '13': [53.65, 12.55, 'Mecklenburg-Vorp.'],
        '14': [51, 13.4, 'Sachsen'],
        '15': [51.95, 11.65, 'Sachsen-Anhalt'],
        '16': [50.9, 11, 'Thüringen'],
      }
      for (const [id, [lat, lon, text]] of Object.entries(centers)) {
        L.marker([lat, lon], {
          interactive: false,
          keyboard: false,
          icon: L.divIcon({ className: 'state-label', html: text, iconSize: [140, 18] }),
        }).addTo(labelsGroup!)
      }
    }
    paint()
    fit()
    if (props.town) focus()
    townLabels()
    message.value = ''
  } catch {
    if (id === request) message.value = 'Kartengrenzen konnten nicht geladen werden.'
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
    L.circleMarker([lat, lon], {
      pane: 'markerPane',
      radius: 5,
      color: '#fff',
      weight: 1,
      fillColor: color,
      fillOpacity: 1,
    })
      .bindTooltip(label(title))
      .addTo(points!)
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
        if (Array.isArray(xy) && f.geometry.type === 'Point')
          marker(xy[1], xy[0], String(f.properties.name || a.label), a.color)
      }
    } catch {
      if (ticket !== layerRequest) return
      amenityRequests.delete(a.key)
      errors.push(a.label)
    }
  }
  if (ticket !== layerRequest) return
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
        L.circleMarker([s.lat, s.lon], {
          pane: 'markerPane',
          radius: 6,
          color: '#fff',
          weight: 1,
          fillColor: '#00796b',
          fillOpacity: 1,
          bubblingMouseEvents: false,
        })
          .bindTooltip(label(s.town + ' · ' + group.length + ' Hochschulmeldungen'))
          .on('click', () => {
            emit('sites', group)
          })
          .addTo(points!)
      }
    } catch {
      errors.push('Hochschulen')
    }
  }
  if (showAirports.value) {
    try {
      airports ??= await $fetch<Airport[]>('/scheduled-airports.json')
      if (ticket === layerRequest)
        for (const a of airports) marker(a.lat, a.lon, `Linienflughafen · ${a.name} ${a.iata}`, '#0f172a')
    } catch {
      errors.push('Linienflughäfen')
    }
  }
  if (ticket === layerRequest && errors.length)
    layerMessage.value = 'Laden fehlgeschlagen: ' + errors.join(', ')
}

const floodService = 'https://rips-gdi.lubw.baden-wuerttemberg.de/arcgis/services/wms/UIS_0100000039300003/MapServer/WMSServer'
const floodLegendUrl = floodService + '?service=WMS&request=GetLegendGraphic&version=1.3.0&format=image/png&layer=0'
const floodBounds: Leaflet.LatLngTuple[] = [[47.529421,7.454744],[49.794465,10.471893]]
const floodStatus = ref('')
const floodInView = ref(false)
const floodNeedsZoom = ref(false)
const floodCenterInBounds = ref(false)
let floodTiles: Leaflet.TileLayer.WMS | undefined
let floodError = false

function updateFloodStatus() {
  if (!map || !props.floodDepth) return
  floodCenterInBounds.value = L.latLngBounds(floodBounds).contains(map.getCenter())
  floodInView.value = map.getBounds().intersects(floodBounds)
  floodNeedsZoom.value = !floodInView.value || map.getZoom() < 12
  if (!floodInView.value) floodStatus.value = 'Der Ausschnitt liegt außerhalb des Dienstgebiets.'
  else if (map.getZoom() < 12) floodStatus.value = 'Tiefen werden ab Zoomstufe 12 eingeblendet.'
  else floodStatus.value = floodError ? 'Kartendaten teilweise oder vollständig nicht geladen.' : 'Ungefärbt bedeutet keinen gesicherten Gefahrenausschluss.'
}
function zoomToFlood() {
  if (!map) return
  const localTown = props.town
  if (localTown?.ars.startsWith('08') && localTown.lat != null && localTown.lon != null)
    map.setView([localTown.lat,localTown.lon],14)
  else if (L.latLngBounds(floodBounds).contains(map.getCenter())) map.setZoom(13)
  else map.setView([49.413,8.69],13)
}
function syncFloodLayer() {
  if (!map) return
  floodTiles?.remove()
  floodTiles = undefined
  floodError = false
  if (!props.floodDepth) return
  floodTiles = L.tileLayer.wms(floodService, {
    layers:'0', styles:'', format:'image/png', transparent:true, version:'1.1.1',
    pane:'floodDepth', bounds:floodBounds, minZoom:12, maxZoom:19, noWrap:true,
    attribution:'Hochwassergefahrenkarte © LUBW · Baden-Württemberg'
  })
  floodTiles.on('loading',()=>{floodError=false;updateFloodStatus()})
  floodTiles.on('tileerror',()=>{floodError=true;updateFloodStatus()})
  floodTiles.addTo(map)
  updateFloodStatus()
}
watch(() => props.floodDepth, () => {syncFloodLayer();paint()})
watch(() => props.states.join(','), draw)
watch([() => props.rows, () => props.summary, () => props.metric, () => props.town?.ars], paint)
watch(
  () => props.town?.ars,
  () => {
    amenityRequests.clear()
    focus()
  },
)
watch([() => props.town?.ars, enabled, showAirports, showUniversities, () => props.preferences], drawPoints, {
  deep: true,
})
onMounted(async () => {
  L = await import('leaflet')
  if (!container.value) return
  map = L.map(container.value, { zoomControl: false, zoomSnap: 0.25, minZoom: 4 }).setView([51, 10], 6)
  const floodPane = map.createPane('floodDepth')
  floodPane.style.zIndex = '430'
  floodPane.style.pointerEvents = 'none'
  map.on('moveend zoomend', updateFloodStatus)
  syncFloodLayer()
  map.on('moveend', townLabels)
  L.control.zoom({ position: 'bottomright' }).addTo(map)
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors',
  }).addTo(map)
  labelsGroup = L.layerGroup().addTo(map)
  points = L.layerGroup().addTo(map)
  let positioned = false
  observer = new ResizeObserver(() => {
    if (!map || !container.value?.clientWidth) return
    map.invalidateSize({ pan: false })
    if (!positioned) {
      positioned = true
      fit()
      focus()
    }
  })
  observer.observe(container.value)
  await Promise.all([draw(), drawPoints()])
})
onBeforeUnmount(() => {
  request++
  layerRequest++
  observer?.disconnect()
  map?.remove()
  map = undefined
})
</script>
