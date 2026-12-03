<template>
  <section id="markt" class="scroll-mt-24 space-y-4 rounded-xl border bg-white p-4">
    <h2 class="text-lg font-semibold">Kaufpreise und regionale Entwicklung</h2>
    <p v-if="!data" role="status">{{ error ? 'Zeitreihen konnten nicht geladen werden.' : 'Zeitreihen werden geladen …' }}</p>
    <template v-else>
      <div class="flex flex-wrap items-end gap-3 text-sm">
        <label v-if="localAreas.length > 1">Teilgebiet für Kaufpreise
          <select v-model="areaId" class="block w-full max-w-xs rounded border p-2">
            <option value="">Teilgebiet auswählen</option>
            <option v-for="id in localAreas" :key="id" :value="id">{{ data.areas[id].name }}</option>
          </select>
        </label>
        <label>Weiteres Marktgebiet
          <select v-model="otherId" class="block w-full max-w-xs rounded border p-2">
            <option value="">Kein Vergleich</option>
            <option v-for="id in choices" :key="id" :value="id">{{ data.areas[id].name }} · {{ data.regions[id.slice(0,2)].name }}</option>
          </select>
        </label>
        <label class="py-2"><input v-model="real" type="checkbox"> In Kaufkraft von 2024</label>
      </div>
      <p class="text-sm text-slate-600">Haus und Bauland · {{ local?.name || 'Teilgebiet offen' }}. Einkommen und Bevölkerung · {{ district?.name || 'Kreis unbekannt' }}. Gemeinsames Berichtsende 2024.</p>
      <div class="overflow-x-auto">
        <table class="w-full text-right text-sm tabular-nums">
          <thead><tr><th class="text-left">Kennzahl</th><th>2024</th><th v-for="n in windows" :key="n">{{ n }} J.</th></tr></thead>
          <tbody><tr v-for="item in metrics" :key="item.key" class="border-t" :class="{ 'bg-sky-50': metric === item.key }">
            <td class="text-left"><button class="py-2 text-left font-medium text-sky-800 underline" @click="metric = item.key">{{ item.label }}</button></td>
            <td>{{ level(value(primary(item.key), item.key, end)) }} {{ item.unit }}</td>
            <td v-for="n in windows" :key="n" class="whitespace-nowrap px-2">{{ delta(growth(primary(item.key), item.key, n)) }}</td>
          </tr></tbody>
        </table>
      </div>
      <div class="flex flex-wrap items-center justify-between gap-2">
        <select v-model="metric" aria-label="Kennzahl im Diagramm" class="rounded border p-2">
          <option v-for="item in metrics" :key="item.key" :value="item.key">{{ item.label }}</option>
        </select>
        <div class="flex gap-1">
          <button v-for="n in windows" :key="n" :aria-pressed="period === n" class="rounded border px-3 py-1 text-sm"
            :class="{ 'bg-sky-800 text-white': period === n }" @click="period = n">{{ n }} J.</button>
        </div>
      </div>
      <div class="rounded-lg bg-slate-50 p-3 text-sm" aria-live="polite">
        <strong>{{ end-period }}–2024 · {{ title }}</strong>
        <p>{{ interpretation }}</p>
        <p v-if="price" class="mt-1">Im Kreis · Bevölkerung {{ delta(growth(district,'population',period)) }} · Einkommen pro Kopf {{ delta(growth(district,'income',period)) }}</p>
      </div>
      <p class="text-sm">{{ price ? 'Euro je m² · Balken zeigen Preisspannen, ↑ eine offene Obergrenze.' : 'Index · Startjahr = 100' }} {{ real && metric !== 'population' ? 'Inflationsbereinigt.' : '' }}</p>
      <svg viewBox="0 0 680 235" class="w-full" role="img" :aria-label="title + ' von ' + (end-period) + ' bis 2024'">
        <g v-for="tick in ticks" :key="tick">
          <line x1="64" x2="665" :y1="y(tick)" :y2="y(tick)" stroke="#e2e8f0"/>
          <text x="57" :y="y(tick)+4" text-anchor="end" font-size="12">{{ fmt(tick) }}</text>
        </g>
        <g v-for="(line,i) in chart" :key="line.label" :fill="line.color">
          <polyline v-if="line.points.length === years.length && line.points.every(p => p.range[0] === p.range[1])"
            :points="line.points.map(p => x(p.year)+','+y(p.range[0])).join(' ')" fill="none" :stroke="line.color" stroke-width="2"/>
          <g v-for="p in line.points" :key="p.year">
            <title>{{ line.label }} · {{ p.year }} · {{ level(p.range) }}</title>
            <circle v-if="p.range[0] === p.range[1]" :cx="x(p.year)" :cy="y(p.range[0])" r="4"/>
            <g v-else :transform="'translate('+(x(p.year)+(i-1)*11)+',0)'">
              <rect x="-4" width="8" :y="y(p.range[1] ?? ceiling)" :height="y(p.range[0])-y(p.range[1] ?? ceiling)" opacity=".76"/>
              <text v-if="p.range[1] == null" y="14" text-anchor="middle">↑</text>
            </g>
          </g>
        </g>
        <text v-for="year in years" :key="year" :x="x(year)" y="228" text-anchor="middle" font-size="12">{{ year }}</text>
      </svg>
      <div class="overflow-x-auto">
        <table class="w-full text-right text-sm tabular-nums">
          <thead><tr><th class="text-left">{{ title }}</th><th>{{ end-period }}</th><th>2024</th><th>Änderung</th><th>Abstand zu DE (Prozentpunkte)</th></tr></thead>
          <tbody><tr v-for="row in chart" :key="row.label" class="border-t">
            <td class="py-2 text-left"><span :style="{color:row.color}">●</span> {{ row.label }}</td>
            <td>{{ level(value(row.source,metric,end-period)) }}</td><td>{{ level(value(row.source,metric,end)) }}</td>
            <td>{{ delta(row.growth) }}</td><td>{{ delta(relative(row.growth, benchmark), '') }}</td>
          </tr></tbody>
        </table>
      </div>
      <details class="text-sm">
        <summary class="cursor-pointer">Alle Jahreswerte anzeigen</summary>
        <div class="overflow-x-auto">
          <table class="w-full text-right tabular-nums">
            <thead><tr><th>Jahr</th><th v-for="row in chart" :key="row.label">{{ row.label }}</th></tr></thead>
            <tbody><tr v-for="year in years" :key="year" class="border-t">
              <td>{{ year }}</td><td v-for="row in chart" :key="row.label" class="whitespace-nowrap p-1">{{ level(value(row.source,metric,year)) }}</td>
            </tr></tbody>
          </table>
        </div>
      </details>
      <p class="text-xs leading-5 text-slate-600">Änderungen gelten für den gesamten Zeitraum. Bei Preisbändern zeigen wir mögliche Grenzen. Umfasst die Spanne null, bleibt die Richtung offen. Ein Strich bedeutet fehlende oder nicht eingrenzbare Werte.</p>
      <details class="text-sm text-slate-600">
        <summary class="cursor-pointer">Quellen, Gebietsstand und Berechnung</summary>
        <p class="mt-2">AK OGA, Immobilienmarktberichte 2021, 2023 und 2025. Freistehende Ein- und Zweifamilienhäuser je m² Wohnfläche, Bauplätze für Eigenheime in mittleren Lagen je m² Grundstück. Die Abgrenzung umfasst je nach Ausgabe auch Misch- und Kerngebiete. Preise sind regionale Orientierungswerte. Zusammensetzung und Gebietsgrenzen können sich ändern.</p>
        <p class="mt-2">Regionale Preisbänder ab 2020, sofern zuordenbar. Für das Land bilden wir den Median der Unter- und Obergrenzen aller Marktgebiete mit gleichem Gewicht je Gebiet. Deutschland zeigt veröffentlichte Mediane. Offene Preisbänder begrenzen die Aussagekraft. Werte sind gerundet.</p>
        <p class="mt-2">VGR der Länder, Reihe 2 Band 3, Tabellen 2.4 und 3. Verfügbares Jahreseinkommen pro Kopf und Einwohner im Jahresdurchschnitt. Bevölkerungsrevisionen können Zeitvergleiche beeinflussen. Kaufkraftbereinigung mit dem deutschen Verbraucherpreisindex, Destatis 61111-0001.</p>
      </details>
    </template>
  </section>
</template>

<script setup lang="ts">
import { bounds, change, relative, type HistoryData, type Interval, type Metric, type Series } from '~/utils/marketTrend'

const props = defineProps<{ ars: string }>()
const { data, error } = useFetch<HistoryData>('/market-history.json', { server: false, deep: false })
const end = 2024
const windows = [1, 3, 4, 5, 10]
const metrics = [
  { key: 'house', label: 'Haus', unit: '€/m²' },
  { key: 'land', label: 'Bauland', unit: '€/m²' },
  { key: 'income', label: 'Einkommen pro Kopf', unit: '€/Jahr' },
  { key: 'population', label: 'Einwohner im Kreis', unit: '' }
] as const
const metric = ref<Metric>('house')
const period = ref(3)
const real = ref(false)
const areaId = ref('')
const otherId = ref('')
const code = computed(() => props.ars === '06415000' ? '06435' : props.ars.slice(0,5))
const district = computed(() => data.value?.regions[code.value])
const choices = computed(() => {
  const areas = data.value?.areas ?? {}
  return Object.keys(areas).sort((a,b) => areas[a].name.localeCompare(areas[b].name, 'de'))
})
const localAreas = computed(() => choices.value.filter(id => id.startsWith(code.value)))
watch(localAreas, ids => { areaId.value = ids.length === 1 ? ids[0] : '' }, { immediate: true })
const local = computed(() => data.value?.areas[areaId.value])
const isPrice = (key: Metric) => key === 'house' || key === 'land'
const price = computed(() => isPrice(metric.value))
const title = computed(() => metrics.find(m => m.key === metric.value)!.label)
const primary = (key: Metric) => isPrice(key) ? local.value : district.value
const years = computed(() => Array.from({ length: period.value+1 }, (_,i) => end-period.value+i))
function value(source: Series | undefined, key: Metric, year: number) {
  const cpi = data.value?.cpi
  const factor = real.value && key !== 'population' && cpi ? cpi[end]/cpi[year] : 1
  return bounds(source?.[key]?.[year], factor)
}
function growth(source: Series | undefined, key: Metric, span: number) {
  return change(value(source,key,end-span), value(source,key,end))
}
const benchmark = computed(() => growth(data.value?.regions.DE,metric.value,period.value))
const interpretation = computed(() => {
  const source = primary(metric.value)
  const start = value(source,metric.value,end-period.value)
  const finish = value(source,metric.value,end)
  if (!start || !finish) return 'Für diesen Zeitraum fehlen regionale Vergleichswerte. Prüfe ein kürzeres Fenster oder die Gebietsauswahl.'
  const movement = growth(source,metric.value,period.value)
  const gap = relative(movement,benchmark.value)
  const exact = start[0] === start[1] && finish[0] === finish[1]
  let direction = 'Die Preisbänder überlappen. Die Richtung bleibt offen.'
  if (exact) direction = 'Veränderung im Kreis: ' + delta(movement) + '.'
  else if (start[1] != null && finish[0] >= start[1]) direction = 'Das regionale Preisniveau ist gestiegen.'
  else if (finish[1] != null && finish[1] <= start[0]) direction = 'Das regionale Preisniveau ist gesunken.'
  if (!gap) return direction
  if (gap[0] > 0) return direction + ' Die Veränderung lag über dem Bundeswert.'
  if (gap[1] != null && gap[1] < 0) return direction + ' Die Veränderung lag unter dem Bundeswert.'
  return direction
})
const chart = computed(() => {
  const db = data.value
  if (!db) return []
  const key = metric.value
  const other = price.value ? db.areas[otherId.value] : db.regions[otherId.value.slice(0,5)]
  const sources = [primary(key),db.regions[code.value.slice(0,2)],other,db.regions.DE]
  return sources.flatMap((source,i) => {
    if (!source || sources.indexOf(source) !== i) return []
    const start = value(source,key,end-period.value)
    const points = years.value.flatMap(year => {
      const range = value(source,key,year)
      if (!range) return []
      if (!price.value && start?.[0]) {
        const index = 100*range[0]/start[0]
        return [{ year, range: [index,index] as Interval }]
      }
      return [{ year, range }]
    })
    return [{ source, label: ['Gebiet','Land','Vergleich','Bund'][i]+' · '+source.name,
      color: ['#0369a1','#b45309','#7c3aed','#166534'][i], points, growth:growth(source,key,period.value) }]
  })
})
const values = computed(() => chart.value.flatMap(s => s.points.flatMap(p => [p.range[0],p.range[1] ?? p.range[0]])))
const floor = computed(() => price.value ? 0 : Math.floor(Math.min(100,...values.value))-1)
const ceiling = computed(() => Math.ceil(Math.max(1,...values.value)*1.06))
const ticks = computed(() => Array.from({length:5},(_,i)=>floor.value+(ceiling.value-floor.value)*i/4))
const x = (year:number) => 85+550*(year-end+period.value)/period.value
const y = (v:number) => 207-185*(v-floor.value)/(ceiling.value-floor.value)
const fmt = (n:number) => n.toLocaleString('de-DE',{maximumFractionDigits:1})
function level(v: Interval | null) {
  if (!v) return '—'
  if (v[0] === v[1]) return fmt(v[0])
  if (v[1] == null) return '≥ '+fmt(v[0])
  return v[0] === 0 ? '< '+fmt(v[1]) : fmt(v[0])+' bis < '+fmt(v[1])
}
function delta(v: Interval | null, unit = ' %') {
  if (!v) return '—'
  const signed = (n:number) => (n > 0 ? '+' : '')+fmt(n)
  if (v[1] === v[0]) return signed(v[0])+unit
  if (v[1] == null) return 'ab '+signed(v[0])+unit
  if (v[0] === -100 && unit) return 'bis '+signed(v[1])+unit
  return signed(v[0])+' bis '+signed(v[1])+unit
}
</script>
