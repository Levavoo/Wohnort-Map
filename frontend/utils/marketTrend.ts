export type Interval = [number, number | null]
export type Observation = number | Interval
export type Metric = 'house' | 'land' | 'income' | 'population'
export type Series = { name: string } & Partial<Record<Metric, Record<number, Observation>>>
export interface HistoryData {
  areas: Record<string, Series>
  regions: Record<string, Series>
  cpi: Record<number, number>
}

export function bounds(value: Observation | undefined, factor = 1): Interval | null {
  if (value == null) return null
  const [low, high] = typeof value === 'number' ? [value, value] : value
  return [low * factor, high == null ? null : high * factor]
}

// The smallest possible change uses the highest starting price and lowest ending price.
export function change(start: Interval | null, end: Interval | null): Interval | null {
  if (!start || !end || start[1] === 0) return null
  const low = start[1] == null ? -100 : 100 * (end[0] / start[1] - 1)
  const high = start[0] === 0 || end[1] == null ? null : 100 * (end[1] / start[0] - 1)
  return low === -100 && high == null ? null : [low, high]
}

export function relative(value: Interval | null, national: Interval | null): Interval | null {
  if (!value || !national || national[0] !== national[1]) return null
  return [value[0] - national[0], value[1] == null ? null : value[1] - national[0]]
}
