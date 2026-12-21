import { extra } from './indicators'
import { bounds, change, type Interval, type HistoryData, type Series } from './marketTrend'
export type Row = Record<keyof typeof extra, number | null> & {
  university_host: boolean
  ars: string
  slug: string
  name: string
  district: string | null
  lat: number | null
  lon: number | null
  status: 'matched' | 'unknown' | 'failed'
  reasons: string[]
  categories: Record<string, number | null>
  score: number | null
  pop: number | null
  density: number | null
  forest: number | null
  crime: number | null
  income: number | null
  jobs: number | null
  uni: number | null
}
export type Town = Row & {
  house: Interval | null
  land: Interval | null
  trend: Interval | null
  landTrend: Interval | null
  groupScores?: (number | null)[]
  coverage?: number | null
  passed?: number
  required?: number
  areas: number
}
export const metrics = {
  ...extra,
  score: ['Passung', 'Punkte', 'Persönliche Gewichtung', [40, 45, 50, 60]],
  house: ['Hauspreis', '€/m²', 'Marktgebiet · Untergrenze 2024', [1500, 2500, 3500, 5000]],
  land: ['Bauland', '€/m²', 'Marktgebiet · Untergrenze 2024', [75, 150, 300, 600]],
  trend: ['Hauspreistrend', '%', '2020–2024 · nominal', []],
  landTrend: ['Baulandtrend', '%', '2020–2024 · nominal', []],
  pop: ['Einwohner', '', 'Gemeinde · 31.12.2025', [5000, 20000, 50000, 100000]],
  density: ['Bevölkerungsdichte', 'Einw./km²', 'Gemeinde · Bevölkerung 2025', [100, 250, 500, 1500]],
  crime: ['Straftaten', 'je 100.000', 'Kreis · PKS 2025 · alle erfassten Fälle', [3500, 5000, 7000, 10000]],
  income: ['Verfügbares Einkommen je Einwohner', '€/Jahr', 'VGR der Länder · Kreis · 2024. Einkommen privater Haushalte nach Steuern und Sozialbeiträgen einschließlich Transfers, geteilt durch alle Einwohner.', [24000, 26000, 28000, 32000]],
  jobs: ['Arbeitslosigkeit', '%', 'Kreis · November 2026', [3, 5, 7, 9]],
  forest: ['Waldanteil', '%', 'Amtliche Flächenerhebung · Waldfläche geteilt durch gesamte Gemeindefläche · 2024', [10, 20, 35, 50]],
  uni: ['Hochschulort · Luftlinie', 'km', 'Luftlinie zum nächsten passenden Hochschulort', [10, 25, 50, 75]],
} as const
export type MapMetric = keyof typeof metrics
export const keys = Object.keys(metrics) as MapMetric[]
export const fmt = (v: number | null | undefined) =>
  v == null ? '–' : v.toLocaleString('de-DE', { maximumFractionDigits: 1 })
export function display(v: number | Interval | null, unit = '') {
  if (v == null) return '–'
  const text =
    typeof v === 'number'
      ? fmt(v)
      : v[1] == null
        ? 'ab ' + fmt(v[0])
        : v[0] === v[1]
          ? fmt(v[0])
          : fmt(v[0]) + ' – ' + fmt(v[1])
  return text + (unit ? ' ' + unit : '')
}
export function value(t: Town, k: MapMetric) {
  const v = t[k]
  if (!Array.isArray(v)) return v
  if (k === 'trend' || k === 'landTrend') return v[0] > 0 ? 1 : v[1] != null && v[1] < 0 ? -1 : 0
  return v[0]
}
export function markets(history: HistoryData) {
  const groups = new Map<string, Series[]>()
  for (const [id, s] of Object.entries(history.areas)) {
    const key = id.slice(0, 5)
    if (!groups.has(key)) groups.set(key, [])
    groups.get(key)!.push(s)
  }
  return new Map(
    [...groups].map(([key, areas]) => {
      function band(k: 'land' | 'house', y: number): Interval | null {
        const a = areas.map((s) => bounds(s[k]?.[y]))
        if (a.some((v) => !v)) return null
        return [
          Math.min(...a.map((v) => v![0])),
          a.some((v) => v![1] == null) ? null : Math.max(...a.map((v) => v![1]!)),
        ]
      }
      const house = band('house', 2024),
        land = band('land', 2024)
      return [
        key,
        {
          house,
          land,
          trend: change(band('house', 2020), house),
          landTrend: change(band('land', 2020), land),
          areas: areas.length,
        },
      ]
    }),
  )
}
export const limits = {
  house: null,
  land: null,
  crime: null,
  jobs: null,
  income: null,
  forest: null,
  score: null,
} as Record<'house' | 'land' | 'crime' | 'jobs' | 'income' | 'forest' | 'score', number | null>
export function filtered(t: Town, filters: typeof limits): Town {
  let status = t.status
  const reasons = [...t.reasons]
  for (const k of Object.keys(filters) as (keyof typeof limits)[]) {
    const n = filters[k],
      v = t[k]
    if (n == null) continue
    const min = ['income', 'forest', 'score'].includes(k)
    if (v == null || (Array.isArray(v) && v[0] <= n && (v[1] == null || v[1] > n))) {
      if (status !== 'failed') status = 'unknown'
      reasons.push(metrics[k][0] + ' · Grenze anhand der Daten nicht eindeutig prüfbar.')
    } else if (min ? value(t, k)! < n : value(t, k)! > n) {
      status = 'failed'
      reasons.push(metrics[k][0] + ' · Grenze verfehlt.')
    }
  }
  return { ...t, status, reasons }
}
export const statusText = { matched: 'Erfüllt', failed: 'Grenze verfehlt', unknown: 'Daten offen' }
export const palette = ['#deebf3', '#a7cbe0', '#699fc3', '#356f9e', '#153e63']
export const trendColors = ['#447b99', '#deded9', '#b26b38']
export const matchColors = ['#e1ede6', '#b6d6c3', '#7eb69b', '#388268', '#145643']
