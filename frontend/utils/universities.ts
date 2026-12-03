export const fields = ['Informatik', 'Ingenieurwesen', 'Recht', 'Verwaltung', 'Humanmedizin', 'Tiermedizin', 'Wirtschaft', 'Kunst und Musik', 'Pädagogik', 'Theologie']
export const kinds = ['Universitäten', 'Fachhochschulen', 'Verwaltungsfachhochschulen', 'Kunsthochschulen', 'Pädagogische Hochschulen', 'Theologische Hochschulen']
export const universityDefaults = { university_field: null, university_kind: null, university_km: null, university_top: null, university_weight: 0 }
export type Site = {
  id: number; name: string; location: string; town: string; state: string; kind: string
  lat: number; lon: number; students: number; fields: string[]; dfg: string | null; km?: number
}
type Rank = { field: string; rank: number; count: number; millions: number }
export type Directory = { sites: Site[]; ranks: Record<string, Rank[]> }

export function kilometres(lat: number, lon: number, s: Site) {
  const rad = Math.PI / 180
  const a = Math.sin((s.lat - lat) * rad / 2) ** 2 +
    Math.cos(lat * rad) * Math.cos(s.lat * rad) * Math.sin((s.lon - lon) * rad / 2) ** 2
  return 12742 * Math.asin(Math.sqrt(Math.min(1, a)))
}
