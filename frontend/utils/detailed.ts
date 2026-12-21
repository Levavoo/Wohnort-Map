import type { Town } from './explore'
import type { FinderPreferences } from '../composables/usePreferenceQuery'

// The anchors are editable planning assumptions, independent of the current results.
// Each tuple contains initial weight, ideal (100 points), and reference (0 points).
export const specs = {
  primary: [5, 3, 20],
  secondary: [4, 6, 30],
  upper: [3, 8, 35],
  u3: [3, 55, 10],
  kita: [4, 95, 65],
  staff: [4, 4, 10],
  house: [3, 2000, 7000],
  land: [3, 100, 750],
  emergency: [5, 8, 40],
  doctor: [3, 4, 20],
  pharmacy: [2, 4, 20],
  violent: [4, 100, 600],
  burglary: [3, 20, 150],
  theft: [1, 750, 4000],
  crime: [0, 3000, 12000],
  safety: [0, 100, 0],
  forest: [4, 45, 0],
  air: [0, 100, 0],
  climate: [0, 100, 0],
  airport: [3, 30, 140],
  oepnv: [0, 100, 0],
  uni: [1, 15, 100],
  income: [2, 32000, 18000],
  jobs: [3, 3, 12],
  grocery: [3, 3, 18],
  gigabit: [2, 95, 0],
  density: [0, 150, 2000],
  young: [0, 19, 10],
  growth: [0, 1, -2],
} as const
export type Key = keyof typeof specs
export const groups: { name: string; weight: number; keys: Key[]; hint?: string }[] = [
  {
    name: 'Schulen',
    weight: 4,
    keys: ['primary', 'secondary', 'upper'],
    hint: 'Modellierte Pkw-Zeit zur nächsten Schule. Der Gemeindewert kann vom eigenen Schulweg abweichen.',
  },
  {
    name: 'Kita & Betreuung',
    weight: 4,
    keys: ['u3', 'kita', 'staff'],
    hint: 'Kreiswerte. Die Quote beschreibt die Nutzung einschließlich Tagespflege. Freie Plätze und der Weg zur Kita sind unbekannt.',
  },
  {
    name: 'Immobilien',
    weight: 4,
    keys: ['house', 'land'],
    hint: 'Für Punkte zählt die Obergrenze des regionalen Preisbands. Bei offenem Ende fehlen Punkte. Das Budget oben bleibt verbindlich.',
  },
  { name: 'Gesundheit', weight: 3, keys: ['emergency', 'doctor', 'pharmacy'] },
  {
    name: 'Sicherheit',
    weight: 3,
    keys: ['violent', 'burglary', 'theft', 'crime', 'safety'],
    hint: 'Gesamtkriminalität enthält auch die Einzelarten. Beide nur bewusst gemeinsam gewichten.',
  },
  { name: 'Natur & Umwelt', weight: 3, keys: ['forest', 'air', 'climate'] },
  { name: 'Mobilität und Hochschulstandorte', weight: 3, keys: ['airport', 'uni', 'oepnv'] },
  { name: 'Wirtschaft', weight: 2, keys: ['income', 'jobs'] },
  { name: 'Alltag & Internet', weight: 2, keys: ['grocery', 'gigabit'] },
  { name: 'Bevölkerung', weight: 2, keys: ['density', 'young', 'growth'] },
]
export const templates: Record<string, number[]> = {
  Ausgewogen: groups.map((g) => g.weight),
  Familie: [5, 5, 3, 5, 4, 2, 2, 1, 2, 2],
  Eigenheim: [2, 2, 5, 2, 3, 3, 2, 2, 2, 2],
  Karriere: [1, 1, 2, 2, 2, 1, 5, 5, 4, 2],
  'Natur & Ruhe': [1, 1, 2, 2, 2, 5, 1, 1, 1, 4],
}
export type Rule = { weight: number; ideal: number; limit: number | null }
export type Profile = {
  advanced: boolean
  coverage: number
  minimums: (number | null)[]
  groups: number[]
  rules: Record<Key, Rule>
}
export const ids = Object.keys(specs) as Key[]
export const lower = (k: Key) => specs[k][1] < specs[k][2]
export function fresh(advanced = true): Profile {
  return {
    advanced,
    coverage: 80,
    minimums: groups.map(() => null),
    groups: groups.map((g) => g.weight),
    rules: Object.fromEntries(
      ids.map((k) => [k, { weight: specs[k][0], ideal: specs[k][1], limit: null }]),
    ) as Record<Key, Rule>,
  }
}
export function encode(p: Profile) {
  const changes = ids.filter(
    (k) => p.rules[k].weight !== specs[k][0] || p.rules[k].ideal !== specs[k][1] || p.rules[k].limit != null,
  )
  return JSON.stringify([
    p.advanced,
    p.coverage,
    p.groups,
    p.minimums,
    ...changes.map((k) => [k, p.rules[k].weight, p.rules[k].ideal, p.rules[k].limit]),
  ])
}
const weight = (n: number) => Number.isInteger(n) && n >= 0 && n <= 5
export function valid(p: Profile) {
  return (
    typeof p.advanced === 'boolean' &&
    Number.isFinite(p.coverage) &&
    p.coverage >= 0 &&
    p.coverage <= 100 &&
    p.groups.length === groups.length &&
    p.groups.every(weight) &&
    p.minimums.length === groups.length &&
    p.minimums.every(
      (v, i) =>
        v == null ||
        (Number.isFinite(v) && v >= 0 && v <= 100 && groups[i].keys.some((k) => p.rules[k].weight)),
    ) &&
    ids.every((k) => {
      const r = p.rules[k]
      return (
        weight(r.weight) &&
        Number.isFinite(r.ideal) &&
        (k === 'growth' || r.ideal >= 0) &&
        (r.limit == null || (Number.isFinite(r.limit) && (k === 'growth' || r.limit >= 0)))
      )
    })
  )
}
export function decode(raw: unknown, advanced = true) {
  try {
    const [a, c, g, m, ...rules] = JSON.parse(String(raw)),
      p = fresh(a)
    p.coverage = c
    p.groups = g
    p.minimums = m
    for (const [k, w, i, l] of rules)
      if (ids.includes(k)) p.rules[k as Key] = { weight: w, ideal: i, limit: l }
    if (valid(p)) return p
  } catch {}
  return fresh(advanced)
}
export type Detail = { key: Key; points: number | null; weight: number }
export function plan(p: Profile) {
  return groups.flatMap((g, i) => {
    const total = g.keys.reduce((s, k) => s + p.rules[k].weight, 0)
    return g.keys
      .map((key) => ({
        key,
        group: i,
        weight: total ? (p.groups[i] * p.rules[key].weight) / total : 0,
        rule: p.rules[key],
      }))
      .filter((x) => x.weight || x.rule.limit != null || (p.minimums[i] != null && x.rule.weight > 0))
  })
}
export function points(k: Key, x: number, ideal: number) {
  const gap = (x - ideal) * (lower(k) ? 1 : -1)
  const span = Math.max(Math.abs(specs[k][2] - specs[k][1]) / 4, (specs[k][2] - ideal) * (lower(k) ? 1 : -1))
  return Math.min(100, Math.max(0, 100 * (1 - gap / span)))
}
export function assess(
  t: Town,
  p: Profile,
  prefs: FinderPreferences,
  items = plan(p),
  details?: Detail[],
  minimum: number | null = null,
  labels?: (k: Key) => string,
) {
  let sum = 0,
    known = 0,
    total = 0,
    passed = 0,
    required = 0
  const failed: string[] = [],
    missing: string[] = []
  function check(ok: boolean | null, label: string) {
    required++
    if (ok === true) passed++
    else
      (ok === false ? failed : missing).push(
        label + (ok === false ? ' · Grenze verfehlt' : ' · nicht prüfbar'),
      )
  }
  if (prefs.population_min != null)
    check(t.pop == null ? null : t.pop >= prefs.population_min, 'Einwohner ≥ ' + prefs.population_min)
  if (prefs.population_max != null)
    check(t.pop == null ? null : t.pop <= prefs.population_max, 'Einwohner ≤ ' + prefs.population_max)
  if (!t.pop) missing.push('Keine bestätigte Wohnbevölkerung im Register 2025.')
  const sums = groups.map(() => ({ sum: 0, n: 0, missing: false }))
  for (const { key, weight, rule, group } of items) {
    const raw = t[key],
      x = Array.isArray(raw) ? raw[1] : raw
    const n = rule.limit
    if (n != null) {
      const ok = Array.isArray(raw)
        ? raw[0] > n
          ? false
          : x != null && x <= n
            ? true
            : null
        : x == null
          ? null
          : lower(key)
            ? x <= n
            : x >= n
      check(ok, (labels?.(key) ?? key) + (lower(key) ? ' ≤ ' : ' ≥ ') + n)
    }
    const result = x == null ? null : points(key, x, rule.ideal)
    if (rule.weight) {
      if (result == null) sums[group].missing = true
      else {
        sums[group].sum += result * rule.weight
        sums[group].n += rule.weight
      }
    }
    total += weight
    if (result != null) {
      known += weight
      sum += result * weight
    }
    details?.push({ key, points: result, weight })
  }
  const groupScores = sums.map((g, i) => {
    const score = g.n ? g.sum / g.n : null,
      limit = p.minimums[i]
    if (limit != null)
      check(
        g.missing || score == null ? null : score + 1e-9 >= limit,
        groups[i].name + ' ≥ ' + limit + ' Punkte',
      )
    return score
  })
  const coverage = total ? Math.min(100, (100 * known) / total) : null
  const score = known ? sum / known : null
  if (minimum != null) check(score == null ? null : score >= minimum, 'Passung ≥ ' + minimum)
  if (total && (!known || (coverage ?? 0) + 1e-8 < p.coverage))
    missing.push('Zu wenig gewichtete Daten für die Rangliste.')
  return {
    ...t,
    groupScores,
    score,
    coverage,
    passed,
    required,
    status: failed.length
      ? ('failed' as const)
      : missing.length
        ? ('unknown' as const)
        : ('matched' as const),
    reasons: [...failed, ...missing],
  }
}
